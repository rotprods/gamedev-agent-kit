# Results: localisation

Run on 2026-12-31. Re-run the same day by a reviewer with the same numbers. Node 22.24.0, ICU 78.3, CLDR 48.0, Unicode 17.0. Python 3.13.18, Pillow 13.0.0, DejaVu Sans.
Data for growth.py and breaks.mjs: the .properties files of https://github.com/yairm210/Unciv (MPL-2.0), branch master on that day
(commit id not recorded: the API was closed to us). The files are not copied here; only counts are shown.

## node plurals.mjs
```text
locale  categories | first integers per category | best two-form error on 0..100 / on 2..1000 / on 0..20
en   one,other | other:0,2,3,4 one:1 | 0.0 % / 0.0 % / 0..20: 0.0 %
es   many,one,other | other:0,2,3,4 one:1 | 0.0 % / 0.0 % / 0..20: 0.0 %
fr   many,one,other | one:0,1 other:2,3,4,5 | 1.0 % / 0.0 % / 0..20: 4.8 %
pt   many,one,other | one:0,1 other:2,3,4,5 | 1.0 % / 0.0 % / 0..20: 4.8 %
de   one,other | other:0,2,3,4 one:1 | 0.0 % / 0.0 % / 0..20: 0.0 %
ru   few,many,one,other | many:0,5,6,7 one:1,21,31,41 few:2,3,4,22 | 34.7 % / 35.9 % / 0..20: 14.3 %
pl   few,many,one,other | many:0,5,6,7 one:1 few:2,3,4,22 | 26.7 % / 27.0 % / 0..20: 14.3 %
cs   few,many,one,other | other:0,5,6,7 one:1 few:2,3,4 | 3.0 % / 0.3 % / 0..20: 14.3 %
ar   few,many,one,two,zero,other | zero:0 one:1 two:2 few:3,4,5,6 many:11,12,13,14 other:100,101,102,200 | 10.9 % / 10.9 % / 0..20: 47.6 %
lv   one,zero,other | zero:0,10,11,12 one:1,21,31,41 other:2,3,4,5 | 27.7 % / 27.9 % / 0..20: 38.1 %
cy   few,many,one,two,zero,other | zero:0 one:1 two:2 few:3 other:4,5,7,8 many:6 | 4.0 % / 0.3 % / 0..20: 19.0 %
ja   other | other:0,1,2,3 | 0.0 % / 0.0 % / 0..20: 0.0 %
zh   other | other:0,1,2,3 | 0.0 % / 0.0 % / 0..20: 0.0 %
th   other | other:0,1,2,3 | 0.0 % / 0.0 % / 0..20: 0.0 %

edge values
 en 1 -> one
 en 1 with one decimal shown -> other
 fr 0 -> one
 fr 1.5 -> one
 ru 21 -> one
 ru 1.5 -> other
 es 1000000 -> many
 fr 1000000 -> many
 en 1000000 -> other
 lv 0 -> zero
 ar 0 -> zero
 en ordinals 1,2,3,4,11,21 -> one,two,few,other,other,one

number and date formats
 en-US  1,234,567.5    1,234   3/4/2026
 es-ES  1.234.567,5    1234    4/3/2026
 de-DE  1.234.567,5    1.234   4.3.2026
 fr-FR  1 234 567,5    1 234   04/03/2026
 ar-EG  ١٬٢٣٤٬٥٦٧٫٥    ١٬٢٣٤   ٤‏/٣‏/٢٠٢٦
 th-TH  1,234,567.5    1,234   4/3/2569
 hi-IN  12,34,567.5    1,234   4/3/2026
```

## python3 -I growth.py DIR
```text
strings translated in all 8 languages: 6348

1) characters
German              n  6348  median 1.07  p90 1.55  p99 2.33  over 1.3x 23.7 %
Spanish             n  6348  median 1.00  p90 1.44  p99 2.12  over 1.3x 17.5 %
French              n  6348  median 1.06  p90 1.50  p99 2.33  over 1.3x 22.8 %
Italian             n  6348  median 1.00  p90 1.44  p99 2.36  over 1.3x 17.2 %
Russian             n  6348  median 1.00  p90 1.48  p99 2.33  over 1.3x 16.8 %
Polish              n  6348  median 1.00  p90 1.54  p99 2.64  over 1.3x 18.8 %
Japanese            n  6348  median 0.50  p90 0.80  p99 1.00  over 1.3x  0.3 %
Simplified_Chinese  n  6348  median 0.38  p90 0.67  p99 1.00  over 1.3x  0.3 %

2) same strings, other measures (check of the measure itself)
German pixels       n  6348  median 1.08  p90 1.57  p99 2.34  over 1.3x 25.7 %
Spanish pixels      n  6348  median 1.03  p90 1.45  p99 2.11  over 1.3x 18.2 %
French pixels       n  6348  median 1.05  p90 1.50  p99 2.22  over 1.3x 22.3 %
Italian pixels      n  6348  median 1.00  p90 1.40  p99 2.32  over 1.3x 15.6 %
Russian pixels      n  6348  median 1.17  p90 1.71  p99 2.72  over 1.3x 34.3 %
Polish pixels       n  6348  median 1.00  p90 1.59  p99 2.59  over 1.3x 22.1 %
Japanese columns    n  6348  median 1.00  p90 1.60  p99 2.00  over 1.3x 25.9 %
Simplified_Chinese columns n  6348  median 0.75  p90 1.18  p99 1.73  over 1.3x  6.0 %

3) without entries identical to English
German              n  4453  median 1.20  p90 1.67  p99 2.54  over 1.3x 33.8 %
Russian             n  5992  median 1.00  p90 1.50  p99 2.40  over 1.3x 17.8 %

4) by English length (characters), German and Russian pooled
2-10                n  5342  median 1.00  p90 1.56  p99 2.80  over 1.3x 16.2 %
11-20               n  3284  median 1.06  p90 1.56  p99 2.14  over 1.3x 24.5 %
21-30               n  1214  median 1.15  p90 1.57  p99 2.05  over 1.3x 29.7 %
31-50               n  1188  median 1.14  p90 1.48  p99 1.89  over 1.3x 25.5 %
51-70               n   516  median 1.11  p90 1.40  p99 1.62  over 1.3x 19.6 %
71-9999             n  1152  median 1.10  p90 1.32  p99 1.58  over 1.3x 11.9 %

5) is the short-string result an effect of the set-up? English 2-10 characters, German + Russian + French + Italian
chars               n 10684  median 1.00  p90 1.50  p99 2.75  over 1.3x 15.2 %  mean 1.12
chars, no same      n  6188  median 1.00  p90 1.75  p99 3.00  over 1.3x 26.2 %  mean 1.21
pixels, no same     n  6188  median 1.14  p90 1.82  p99 3.11  over 1.3x 31.5 %  mean 1.26
```

## node breaks.mjs DIR
```text
Japanese            strings  6284 | cut by UTF-16 unit splits a character:   0.0 % | break at any character hits a banned place:   9.5 % (without small kana and long mark:   3.9 %) | falls inside a word:  49.1 % (locale en:  49.1 %)
Simplified_Chinese  strings  6210 | cut by UTF-16 unit splits a character:   0.0 % | break at any character hits a banned place:   5.7 % (without small kana and long mark:   5.7 %) | falls inside a word:  36.0 % (locale en:  36.0 %)
Thai                strings   868 | cut by UTF-16 unit splits a character:  23.1 % | break at any character hits a banned place:   0.0 % (without small kana and long mark:   0.0 %) | falls inside a word:  72.2 % (locale en:  72.2 %)
English             strings  1995 | cut by UTF-16 unit splits a character:   0.0 % | break at any character hits a banned place:   0.0 % (without small kana and long mark:   0.0 %) | falls inside a word:  92.3 % (locale en:  92.3 %)

Thai sample, no spaces: none -> ยินดี | ต้อนรับ | สู่ | เมือง | ของ | เรา

bidi: level name inside an Arabic sentence is stored in logical order; isolate it with U+2068 ... U+2069
2068 4c 65 76 65 6c 20 33 2069
```

## What else could explain each number

| Result | Other explanation | Test | Outcome |
|---|---|---|---|
| Russian/Polish break a two-string switch | The number range | 0..20, 0..100, 2..1000 | Holds in all three; Czech and Welsh look small on 2..1000 only because 2, 3, 4 are few numbers |
| Russian/Polish | A translator picking bad strings | each slot takes its best form | This is the best case, so it is a floor |
| Short strings grow far less than the IBM table | Entries left in English, pixels | section 5 | Mean still 1.12 to 1.26, against 2 to 3 in the table |
| Japanese banned places | The ban list is strict | small kana and long mark removed | 9.5 % falls to 3.9 % |
| Growth over 1.3x | Characters are not width | pixels and East Asian columns | Changes a lot: Russian 16.8 % to 34.3 %, Japanese 0.3 % to 25.9 % |
| Growth | Different strings per language | same keys for all eight | Controlled |
| "Falls inside a word" | The segmenter locale picks the dictionary | locale th/ja against en | Same numbers: the script picks it |
| "Falls inside a word" for English 92 % | Sanity control | spaced language | As expected: per-character wrap is wrong there too |

Limits: one game, one day, community translations of unknown quality; DejaVu is not a game's font; the ban list in
breaks.mjs is a small part of UAX 14. Its Japanese 9.5 % assumes strict breaking; without small kana and the long mark it
is 3.9 %. No text was drawn in an engine.
Reading the wrap numbers: Japanese and Chinese normally break between characters, so "falls inside a word" is a fault only
for Thai (and English). For them the fault to count is the banned place.
