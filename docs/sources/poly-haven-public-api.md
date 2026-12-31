# Poly-Haven/Public-API

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Use the service under its terms; learn API habits, do not copy the server code.

| | |
|---|---|
| Repository | [Poly-Haven/Public-API](https://github.com/Poly-Haven/Public-API), commit `ff96508111` |
| Licence | AGPL code, CC0 assets (ToS.md); API use under own terms |
| Verdict | **link**: good to know that it exists |
| Read | 17 %: 101 of 580 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["App"]
  n1["Asset list"]
  n2["Files"]
  n3["v2 files"]
  n4["Filters"]
  n5["Search route"]
  n6["Search core"]
  n7["Rate limit"]
  n8["Key limit"]
  n9["v2 cache"]
  n10["Image URLs"]
  n11["Terms"]
  n0 -->|calls| n1
  n0 -->|calls| n2
  n0 -->|calls| n5
  n1 -->|calls| n4
  n5 -->|checks| n7
  n5 -->|calls| n6
  n3 -->|checks| n8
  n3 -->|configures| n9
  n1 -->|calls| n10
  n11 -->|configures| n0
```

- **App**: server, headers, docs routes (`app.ts`)
- **Asset list**: lists assets with filters (`routes/assets.ts`)
- **Files**: file tree per asset (`routes/files.ts`)
- **v2 files**: gated files with early-access 403 (`routes/v2/files.ts`)
- **Filters**: category and attribute filtering, typo 400 (`utils/assetFilters.ts`)
- **Search route**: hybrid search endpoint (`routes/v2/search.ts`)
- **Search core**: gates, fuses keyword and semantic (`utils/assetSearch.ts`)
- **Rate limit**: per IP sliding window (`utils/rateLimit.ts`)
- **Key limit**: token bucket per API key (`utils/keyRateLimit.ts`)
- **v2 cache**: cache headers per status (`utils/v2Cache.ts`)
- **Image URLs**: versioned CDN thumbnails (`utils/imgUrl.ts`)
- **Terms**: conditions of API use (`ToS.md`)

## What we took from it

### An unknown filter value is a 400, not an empty page

The API keeps a list of accepted values per filter key and rejects others, so a typo fails loudly. Copy this in any asset search tool an agent calls. [`assetFilters.ts:103`](https://github.com/Poly-Haven/Public-API/blob/ff96508111013b5cf267c6aace12dc016510a39e/utils/assetFilters.ts#L103)

- Solves: An empty result makes an agent conclude the asset does not exist.
- Check: Call your own search with a misspelled filter; it must error and name the valid values.

### One request per 'Referer' or user agent that names your software

Poly Haven's terms require every live API call to carry a Referer or user agent unique to your software. No key is needed for v1. Credit is required only for live API use, not for CC0 files already downloaded or self-hosted. There is no uptime guarantee. [`ToS.md:17`](https://github.com/Poly-Haven/Public-API/blob/ff96508111013b5cf267c6aace12dc016510a39e/ToS.md#L17)

- Solves: An agent that downloads once and ships CC0 files owes no credit; a tool that calls the API does.
- Check: Grep the fetch code for a custom User-Agent header.

### Search routes are limited per IP to 150 a minute per node

The search limiter is a 150 per 60 s sliding window per IP, held per server node. Over it you get 429 with Retry-After. Text behind one carrier NAT shares the bucket. This limiter is used by the search routes read; it is not a published promise. [`rateLimit.ts:40`](https://github.com/Poly-Haven/Public-API/blob/ff96508111013b5cf267c6aace12dc016510a39e/utils/rateLimit.ts#L40)

- Solves: An agent running many searches should pace itself and honour Retry-After.
- Check: Read the constant; do not probe the live service.

### v2 files of early-access assets return 403 with a date

On /v2/files/:id an early-access asset answers 403 and includes early_access_until. A failed database read answers 503, never a cached 404. Listings still include early-access metadata, so a listed asset is not always downloadable. [`files.ts:33`](https://github.com/Poly-Haven/Public-API/blob/ff96508111013b5cf267c6aace12dc016510a39e/routes/v2/files.ts#L33)

- Solves: A fetch script must treat 403 as 'not yet' and 503 as 'retry', not as 'missing'.
- Check: Handle both codes in the download step and log the date.

### v1 early-access listing is due to freeze

The code has a v1 freeze: once an allowlist file is filled, v1 with future=true hides early-access assets added later. The comment says it is switched on at year end. v2 lists them but gates the files behind a key. [`v1Freeze.ts:8`](https://github.com/Poly-Haven/Public-API/blob/ff96508111013b5cf267c6aace12dc016510a39e/utils/v1Freeze.ts#L8)

- Solves: Once on, a script that relied on v1 future=true no longer sees newer early-access assets until their release date.
- Check: constants/v1_ea_allowlist.json was null at the commit read, so not yet on there; the live service was not checked.

### Cache API answers for 12 hours

The files route sends max-age 43200 (12 h) with stale-while-revalidate 86400; errors are no-store. A client can safely keep file trees for 12 hours and need not refetch per asset use. [`files.ts:56`](https://github.com/Poly-Haven/Public-API/blob/ff96508111013b5cf267c6aace12dc016510a39e/routes/files.ts#L56)

- Solves: Fewer calls for an agent that loops over the same assets.
- Check: Read the Cache-Control header of one files response.

### Search queries are at most 100 characters

Search normalises the query (spaces collapsed, lower case) and rejects more than 100 characters. Results under similarity 0.35 are cut, but the author says a score cannot tell 'not there' from 'there'. [`assetSearch.ts:25`](https://github.com/Poly-Haven/Public-API/blob/ff96508111013b5cf267c6aace12dc016510a39e/utils/assetSearch.ts#L25)

- Solves: An agent should send short noun phrases and judge the hits itself, not trust a non-empty list.
- Check: Search for a made-up object; hits may still come back.

### Thumbnail URLs should name the image format

Symptom: scripts get a PNG four times the size, or a browser gets it because a script asked first. Cause: the CDN chooses WebP or PNG from the Accept header without Vary, and a shared cache stores whichever came first. Fix: keep format=webp in the URL. [`imgUrl.ts:51`](https://github.com/Poly-Haven/Public-API/blob/ff96508111013b5cf267c6aace12dc016510a39e/utils/imgUrl.ts#L51)

- Solves: Matters when an agent builds thumbnail URLs by hand.
- Check: Request the given URL unchanged; do not strip its query parameters.

### Keyed v2 limit: 300 burst, 60 a minute

Each API key has a token bucket of 300 requests refilling at 60 per minute. It only logs unless an environment switch turns enforcement on. Failed key checks are always limited to 30 a minute per IP. [`keyRateLimit.ts:17`](https://github.com/Poly-Haven/Public-API/blob/ff96508111013b5cf267c6aace12dc016510a39e/utils/keyRateLimit.ts#L17)

- Solves: Plan bulk file requests under one request per second.
- Check: Constants only; do not test against the live service.

### Category filters include all subcategories

A category matches the node and every descendant. Unknown values are rejected instead of returning nothing. [`assetFilters.ts:52`](https://github.com/Poly-Haven/Public-API/blob/ff96508111013b5cf267c6aace12dc016510a39e/utils/assetFilters.ts#L52)

- Solves: An agent need not enumerate leaf categories.
- Check: Query a parent category and check a child's asset is listed.

## What nobody has read

- embedding, keyword index, rank fusion, similar assets, key auth, admin, stats, sponsor and webhook routes, tests: server internals outside the packet
- utils/assetSearch.ts after line 143, routes/search.ts after line 46: page limit; not needed for client rules
