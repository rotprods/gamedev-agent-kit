# Localisation: text that survives other languages

**Trust.** **Read** = from a source below, not run in a game. **Measured** = our scripts ([results](https://github.com/rotprods/gamedev-agent-kit/blob/main/lab/guide-tests/localisation/RESULTS.md)):
Node 22.24 (ICU 78.3, CLDR 48) and the translation files of one open game, Unciv, on 2026-12-31. **Idea** = never tried.

**Order:** keys and messages, pseudo-localisation in the daily build, fonts, then real translations.

## 1. Keys and messages
- One key per whole sentence, with named placeholders: `{character} picked up the {weapon}`. Translators must move them.
- Never build a sentence from parts: agreement and word order differ. Godot's `%s` form moves slots but not their order.
- Unciv, which does join parts, lets each language file set cause/effect order, where conditions go, and what a space is.
- The same English word may need two strings ("Close" the action, "close" the distance): give a context.
- ICU MessageFormat: make `plural` or `select` the outermost structure with full sentences inside; `select` outside `plural`.
  `other` is required. An apostrophe quotes syntax; `''` is a literal one.
- **Check:** every language has every key, with the same placeholder names; no visible string is written in code.

## 2. Plurals
`count == 1 ? one : other` is English. **Measured:** even with the best string in each of the two slots, the form is wrong for:

| Language | Categories | Wrong on 0..100 | Wrong on 0..20 |
|---|---|---|---|
| Russian | one, few, many, other | 34.7 % | 14.3 % |
| Polish | one, few, many, other | 26.7 % | 14.3 % |
| Arabic | zero, one, two, few, many, other | 10.9 % | 47.6 % |
| Czech | one, few, many, other | 3.0 % | 14.3 % |

- Test with 0, 1, 2, 5, 11, 21, 22, 100 and a decimal. Russian 21 is `one`; French 0 and 1.5 are `one`; Latvian 0 is `zero`.
- A shown decimal changes the answer: English `1.0` is `other`. Pass the format options to the plural call.
- Spanish, French and Portuguese have `many` for 1 000 000. Ordinals are another table: English 21 is `one`, 11 `other`.
- Godot `tr_n()` takes integers, zero or more; its CSV (since 4.6) takes a gettext-style `?pluralrule`, which is not CLDR's categories.

## 3. Text growth
**Measured** on 6348 strings translated in all eight languages, translation over English:

| Language | Median | p90 | Over 1.3x in characters | Over 1.3x in width |
|---|---|---|---|---|
| German | 1.07 | 1.55 | 23.7 % | 25.7 % (pixels) |
| French | 1.06 | 1.50 | 22.8 % | 22.3 % (pixels) |
| Russian | 1.00 | 1.48 | 16.8 % | 34.3 % (pixels) |
| Japanese | 0.50 | 0.80 | 0.3 % | 25.9 % (wide characters as 2) |

- **Measure width, not characters.** The count hides wide Cyrillic and full-width Japanese.
- A W3C page relays IBM's table: 200 to 300 % on average for English of up to 10 characters, into European languages.
  Here those short strings averaged 1.12 to 1.26x (four European languages), with 1 % at about 3x.
  Plan for the tail, not for one factor. One game only, and game translators may shorten to fit.
- Godot's page calls an expansion of 0.3 enough for most cases. In German, French, Russian, Polish, Spanish, Italian and Japanese,
  one string in three to seven grew past 1.3x in width. In Simplified Chinese, one in seventeen.
- Let containers grow and labels wrap. **Check:** run each language and fail clipped or overlapping text.

## 4. Pseudo-localisation
- Godot (project settings): `replace_with_accents`, `double_vowels`, `expansion_ratio`, `fake_bidi`, `override`,
  `prefix`/`suffix`, `skip_placeholders`. Unity's Localization package has a Pseudo-Locale asset.
- Use accents (missing glyphs), brackets at both ends (cuts), +30 % and, for short labels, +100 % (idea), and fake bidi.
- **Seen as:** plain English = string not keyed; missing bracket = clipped; boxes = no glyph.

## 5. Fonts
- Godot: its page says the default font covers only a subset of Latin-1. Add fallback fonts; they work whatever the
  current language is, which matters for chat.
- Chinese, Japanese and Korean share code points with different shapes. Pick the region's font or tag the language
  (`locl`); Noto CJK ships region-specific files.
- **Check:** collect every character in every table and ask the font chain for each one.

## 6. Right to left
- Mirror layout, not the world. Godot mirrors anchors, containers and some controls by itself; coordinates are **not**
  mirrored; `layout_direction` overrides a control.
- Numbers and Latin names run left to right inside Arabic or Hebrew. Isolate inserted text: `<bdi>` or `dir="auto"` in
  HTML, U+2068 ... U+2069 in plain strings. RLM and LRM can patch spill-over, but
  they do not give the inserted text its own direction.
- Do not reverse strings yourself where the engine runs the bidi algorithm: keep logical order.

## 7. Line breaking

| Script | Rule | Measured: fault of a naive method on real strings |
|---|---|---|
| Thai, Lao, Khmer | no spaces, wrap by word, needs a dictionary | per-character wrap lands inside a word 72 % of the time |
| Japanese | wraps by character, with banned line starts and ends | 9.5 % of positions banned (strict list); 3.9 % without small kana and long mark |
| Chinese | the same | 5.7 % |
| Thai | cut by UTF-16 unit (typewriter text, truncation) | splits a character 23 % of the time |

- `Intl.Segmenter('th', {granularity: 'word'})` split our sample into six words; with locale `en` the counts over all strings were the same.
- Cut and reveal by grapheme, never by `string.length`.
- ICU uses a dictionary for Thai and Lao line breaks. For Japanese and Chinese phrase wrapping, BudouX is a small
  library; not tried here.

## 8. Numbers, dates, voice
- Never format by hand. **Measured** for 1234567.5: `1,234,567.5` en-US, `1.234.567,5` es-ES, `12,34,567.5` hi-IN.
  es-ES writes `1234` with no separator; `ar-EG` uses other digits; `th-TH` shows year 2569 for 2026.
- Parse saves and network data in one fixed format, never the player's.
- Voice: one line, one key, same key for audio and subtitle. Godot can remap a sound per locale. Lip sync and cutscene
  length change with the language: drive the timeline from the audio length (idea).

## Engines and gaps
Unity's plural formatter follows CLDR (`{0:plural:...}`); the web has `Intl`. Not read: Unreal, UAX 9 and 14 themselves,
voice production, console rules. No engine was run.

## Sources
Opened 2026-12-31.
- [CLDR plurals.xml](https://github.com/unicode-org/cldr) (Unicode licence) and Node's `Intl` built on it.
- [ICU user guide](https://github.com/unicode-org/icu) (Unicode licence): messages, bidi, boundary analysis, break rules.
- [W3C i18n articles](https://github.com/w3c/i18n-drafts) (W3C): text size, composite messages, inline bidi, line breaking.
- [Godot docs](https://github.com/godotengine/godot-docs) (CC BY 3.0): internationalising, pseudo-localisation, CSV, gettext.
- [Unity Localization docs](https://github.com/needle-mirror/com.unity.localization) (Unity Companion, a mirror).
- [Noto CJK](https://github.com/notofonts/noto-cjk) (OFL): region files. [BudouX](https://github.com/google/budoux) (Apache-2.0): readme.
- [Unciv](https://github.com/yairm210/Unciv) (MPL-2.0): translation files, measured and not copied.
