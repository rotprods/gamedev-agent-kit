#!/usr/bin/env python3
"""Study a public repository of GitHub at a distance, and prove what was read.

    study.py map OWNER/NAME -o map.json              files worth reading and which uses which
    study.py list map.json [REGEX]                   paths, size and how many files use each one
    study.py read map.json ledger.jsonl PATH[:A-B]   show files; the ledger keeps what was shown
    study.py find map.json REGEX [PATH_REGEX]        search in at most 400 files
    study.py check map.json notes.json ledger...     share read, and every quote looked up again
    study.py pages [--check]                         write docs/sources from the files in sources/

Files go to memory and to the screen. Nothing of the repository is saved or run.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCES = HERE / "sources"
PAGES = HERE.parent.parent / "docs/sources"
PAGE = 27_000  # characters in one screen
MOST = 400  # files in one search
KINDS = {
    "code": "py js mjs cjs jsx ts tsx vue svelte rs go cs c h cpp cc cxx hpp inl mm m gd lua sh ps1"
    " rb java kt swift cu cuh",
    "shader": "metal glsl vert frag wgsl hlsl hlsli fx fxh usf ush shader cginc compute gdshader"
    " gdshaderinc comp mmg",
    "docs": "md mdx rst txt adoc",
    "config": "toml yaml yml json cfg ini",
}
KIND = {"." + end: kind for kind, ends in KINDS.items() for end in ends.split()}
VENDORED = re.compile(
    r"(^|/)(node_modules|vendor(ed)?|third[-_]?party|extern(al)?|dist|build|out|target|site-packages|wheels|locales?|i18n)/",
    re.I,
)
GENERATED = re.compile(
    r"\.min\.|\.bundle\.|\.d\.ts$|\.g\.cs$|_pb2\.py$|\.lock$|-lock\.|\.designer\.cs$|\.map$", re.I
)
TRANSLATED = re.compile(r"[._-](zh|cn|ja|jp|ko|fr|de|es|pt|ru|it|tr|vi|ar)([_-]\w+)?\.mdx?$", re.I)
USES = [
    r"^\s*from\s+(\.*[\w.]*)\s+import",
    r"^\s*import\s+([\w.]+)\s*$",
    r"""(?:from|require\(|import\(|import|load\()\s*['"]([^'"]+)['"]""",
    r'^\s*#\s*include\w*\s*["<]([^">]+)[">]',
    r"^\s*(?:pub(?:\([^)]*\))?\s+)?mod\s+(\w+)\s*;",
    r"\]\(([^)#\s]+)",
]
ENDS = (
    "",
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".mjs",
    ".rs",
    "/__init__.py",
    "/index.ts",
    "/index.js",
    "/mod.rs",
)
RELATIONS = ("feeds", "calls", "checks", "configures", "draws", "streams")
VERDICTS = {
    "adopt": "use it",
    "learn": "take the ideas, not the code",
    "link": "good to know that it exists",
    "reject": "do not use it",
}


def get(url: str) -> bytes:
    for turn in range(4):
        try:
            with urllib.request.urlopen(url, timeout=30) as answer:
                return answer.read()
        except urllib.error.HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504) or turn == 3:
                raise
        except (urllib.error.URLError, TimeoutError):
            if turn == 3:
                raise
        time.sleep(2 * (turn + 1))
    raise AssertionError


def api(path: str) -> dict:
    return json.loads(get("https://api.github.com/" + path))


def fetch(source: str, commit: str, path: str) -> str | None:
    """The text of one file, or None when it does not exist. Any other failure is raised."""
    try:
        data = get(
            f"https://raw.githubusercontent.com/{source}/{commit}/{urllib.parse.quote(path)}"
        )
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise
    return data.decode("utf-8", "replace")


def fetch_all(data: dict, paths) -> dict[str, str | None]:
    paths = list(paths)
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        return dict(
            zip(
                paths,
                pool.map(lambda p: fetch(data["source"], data["commit"], p), paths),
                strict=True,
            )
        )


def make_map(source: str, ref: str, links: int, also: tuple[str, ...] = ()) -> dict:
    tree = api(f"repos/{source}/git/trees/{ref}?recursive=1")
    if tree.get("truncated"):
        print("GitHub cut the list of files: this map is not complete", file=sys.stderr)
    kinds = KIND | {"." + end.lstrip("."): "code" for end in also}
    keep, skipped, unknown = {}, Counter(), Counter()
    for item in tree["tree"]:
        path = item["path"]
        end = os.path.splitext(path)[1].lower()
        kind = kinds.get(end)
        if item["type"] != "blob":
            continue
        why = (
            "media or other"
            if not kind and not VENDORED.search(path)
            else "vendored or built"
            if VENDORED.search(path)
            else "generated"
            if GENERATED.search(path)
            else "translation"
            if TRANSLATED.search(path)
            else "data"
            if kind == "config" and item["size"] > 20_000
            else None
        )
        if why:
            skipped[why] += 1
            if why == "media or other":
                unknown[end or "no extension"] += 1
        else:
            keep[path] = {"path": path, "kind": kind, "bytes": item["size"], "used_by": 0}
    data = {
        "source": source,
        "commit": tree["sha"],
        "files": list(keep.values()),
        "links": [],
        "skipped": dict(skipped),
        "other": dict(unknown.most_common(12)),
    }
    if len(keep) <= links:
        stems = defaultdict(list)
        for path in keep:
            stems[os.path.splitext(os.path.basename(path))[0]].append(path)
        found = set()
        for path, text in fetch_all(data, keep).items():
            for pattern in USES:
                for target in re.findall(pattern, text or "", re.M):
                    other = local(path, target, keep, stems)
                    if other and other != path:
                        found.add((path, other))
        data["links"] = sorted(map(list, found))
        for _, other in found:
            keep[other]["used_by"] += 1
    return data


def local(path: str, target: str, files: dict, stems: dict) -> str | None:
    """The file of this repository that a line names, or None when it is a package from outside."""
    here = os.path.dirname(path)
    target = target.removeprefix("res://").split("?")[0]
    guesses = [os.path.join(here, target), target]
    if path.endswith(".py"):
        name = target.lstrip(".")
        base = here
        for _ in range(len(target) - len(name) - 1):
            base = os.path.dirname(base)
        inner = name.replace(".", "/")
        guesses = [os.path.join(base, inner)] if target.startswith(".") else [inner, "src/" + inner]
    for guess in guesses:
        for end in ENDS:
            name = os.path.normpath(guess).replace(os.sep, "/") + end
            if name in files:
                return name
    same = stems.get(os.path.splitext(os.path.basename(target))[0], [])
    return (
        same[0]
        if len(same) == 1 and KIND.get(os.path.splitext(path)[1]) != "docs" and "/" not in target
        else None
    )


def read(data: dict, ledger: Path, wanted: list[str]) -> None:
    room = PAGE
    for number, want in enumerate(wanted):
        path, start, end = re.fullmatch(r"(.+?)(?::(\d+)-(\d+))?", want).groups()
        text = fetch(data["source"], data["commit"], path)
        if text is None:
            print(f"not found: {path}")
            continue
        lines = text.splitlines()
        first, last = int(start or 1), min(int(end or len(lines)), len(lines))
        shown = first - 1
        print(f"===== {path} ({len(lines)} lines)")
        for n in range(first, last + 1):
            row = f"{n}\t{lines[n - 1][:600]}"
            if len(row) + 1 > room:
                break
            print(row)
            room -= len(row) + 1
            shown = n
        if shown >= first:
            with ledger.open("a", encoding="utf-8") as out:
                out.write(json.dumps([path, first, shown, len(lines)]) + "\n")
        if shown < last:
            print(
                "The screen is full, go on with:",
                f"{path}:{shown + 1}-{last}",
                *wanted[number + 1 :],
            )
            return


def find(data: dict, pattern: str, where: str) -> int:
    paths = [f["path"] for f in data["files"] if re.search(where, f["path"])]
    if len(paths) > MOST:
        print(f"{len(paths)} files: give a narrower PATH_REGEX, {MOST} at most")
        return 1
    room = PAGE
    for path, text in fetch_all(data, paths).items():
        for n, line in enumerate((text or "").splitlines(), 1):
            if re.search(pattern, line):
                row = f"{path}:{n}: {line.strip()[:220]}"
                room -= len(row)
                if room < 0:
                    print("Too many lines: narrow the search")
                    return 0
                print(row)
    return 0


def coverage(data: dict, ledgers: list[Path]) -> dict:
    size = {f["path"]: f["bytes"] for f in data["files"]}
    seen: dict[str, set] = defaultdict(set)
    length = {}
    for ledger in ledgers:
        for row in ledger.read_text(encoding="utf-8").splitlines():
            path, first, last, lines = json.loads(row)
            seen[path].update(range(first, last + 1))
            length[path] = lines
    return {
        "text_bytes": sum(size.values()),
        "read_bytes": round(sum(size.get(p, 0) * len(s) / length[p] for p, s in seen.items())),
        "files": len(size),
        "files_opened": len(seen),
        "outside": sorted(set(seen) - set(size)),
        "files_whole": sum(len(s) >= length[p] for p, s in seen.items()),
    }


def wrong_quotes(data: dict, claims: list[dict]) -> list[str]:
    def flat(text):
        return re.sub(r"\s+", " ", text).strip()

    texts, out = fetch_all(data, {c["file"] for c in claims}), []
    for claim in claims:
        text, quote = texts[claim["file"]], flat(claim.get("quote", ""))
        place = f"{claim['title']}: {claim['file']}:{claim['line']}"
        if text is None:
            out.append(f"{place}: no such file")
        elif len(quote) < 8:
            out.append(f"{place}: the quote is too short")
        elif quote not in flat(text):
            out.append(f"{place}: the quote is not in the file")
        elif quote not in flat(
            " ".join(text.splitlines()[max(0, claim["line"] - 4) : claim["line"] + 14])
        ):
            out.append(f"{place}: the quote is on another line")
    return out


def faults(item: dict) -> list[str]:
    """What is wrong in the file of one source."""
    fields = (
        "source",
        "commit",
        "licence",
        "verdict",
        "why",
        "read",
        "date",
        "graph",
        "claims",
        "not_read",
    )
    out = [f"missing: {f}" for f in fields if f not in item]
    if out:
        return out
    if item["verdict"] not in VERDICTS:
        out.append(f"unknown verdict: {item['verdict']}")
    names = [n["id"] for n in item["graph"]["nodes"]]
    out += [f"twice in the graph: {n}" for n, times in Counter(names).items() if times > 1]
    for edge in item["graph"]["edges"]:
        out += [
            f"an edge goes to {edge[end]}, which is not a node"
            for end in ("from", "to")
            if edge[end] not in names
        ]
        if edge["rel"] not in RELATIONS:
            out.append(f"unknown relation: {edge['rel']}")
    for claim in item["claims"]:
        out += [
            f"{claim.get('title')}: no {f}"
            for f in ("text", "kind", "file", "line", "value")
            if not claim.get(f)
        ]
    return out


def slug(item: dict) -> str:
    name = item["source"] + " " + item.get("part", "")
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def title(item: dict) -> str:
    return item["source"] + (f": {item['part']}" if item.get("part") else "")


def share(item: dict) -> str:
    part = 100 * item["read"]["read_kb"] / max(item["read"]["text_kb"], 1)
    return "all of it" if part >= 97 else f"{part:.0f} %" if part >= 1 else "under 1 %"


def text(value) -> str:
    return str(value).replace("<", "&lt;").replace("](", "]\\(").replace("\n", " ").strip()


def label(value) -> str:
    """Text that Mermaid takes inside a box."""
    return re.sub(r'["\[\]{}<>|`]', "'", str(value))


def page(item: dict) -> str:
    home = f"https://github.com/{item['source']}"

    def link(claim: dict) -> str:
        path = urllib.parse.quote(claim["file"])
        name = f"{claim['file'].split('/')[-1]}:{claim['line']}"
        return f"[`{name}`]({home}/blob/{item['commit']}/{path}#L{claim['line']})"

    amount = f"{item['read']['read_kb']} of {item['read']['text_kb']} KB of text"
    ids = {n["id"]: f"n{i}" for i, n in enumerate(item["graph"]["nodes"])}
    rows = [
        f"# {title(item)}",
        "",
        "<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->",
        "",
        text(item["why"]),
        "",
        "| | |",
        "|---|---|",
        f"| Repository | [{item['source']}]({home}), commit `{item['commit'][:10]}` |",
        f"| Licence | {text(item['licence']).replace('|', '/')} |",
        f"| Verdict | **{item['verdict']}**: {VERDICTS[item['verdict']]} |",
        f"| Read | {share(item)}: {amount}, on {item['date']} |",
        "| Run | no. Everything here comes from reading |",
        "",
        "## How it is built",
        "",
        "```mermaid",
        "flowchart LR",
        *(f'  {ids[n["id"]]}["{label(n["label"])}"]' for n in item["graph"]["nodes"]),
        *(f"  {ids[e['from']]} -->|{e['rel']}| {ids[e['to']]}" for e in item["graph"]["edges"]),
        "```",
        "",
        *(
            f"- **{text(n['label'])}**: {text(n['does'])} (`{n['file']}`)"
            for n in item["graph"]["nodes"]
        ),
        "",
        "## What we took from it",
        "",
    ]
    for claim in sorted(item["claims"], key=lambda c: -c["value"]):
        rows += [f"### {text(claim['title'])}", "", f"{text(claim['text'])} {link(claim)}", ""]
        rows += [f"- Solves: {text(claim['why'])}"] if claim.get("why") else []
        rows += [f"- Check: {text(claim['how_to_check'])}"] if claim.get("how_to_check") else []
        rows += [""] if rows[-1] else []
    rows += ["## What nobody has read", ""]
    rows += [f"- {text(n['what'])}: {text(n['why'])}" for n in item["not_read"]] or [
        "Nothing is left."
    ]
    return "\n".join(rows) + "\n"


def index(items: list[dict]) -> str:
    rows = [
        "# Sources, one by one",
        "",
        "<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->",
        "",
        "Each page has the graph of one open source project, what is worth taking from it with the",
        "file and the line, and what nobody has read yet. The share is counted from a log of the",
        "lines that were shown, not estimated.",
        "",
        "Nothing here was installed or run. A number is what the code or its author says.",
        "",
        "| Source | Verdict | Read | Findings | Good for |",
        "|---|---|---|---|---|",
    ]
    for item in items:
        why = item["why"].replace("|", "/").replace("\n", " ")
        rows.append(
            f"| [{title(item)}]({slug(item)}.md) | {item['verdict']} | {share(item)}"
            f" | {len(item['claims'])} | {why} |"
        )
    return "\n".join(rows) + "\n"


def pages(check: bool) -> int:
    items = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(SOURCES.glob("*.json"))]
    wrong = [f"{i.get('source')}: {fault}" for i in items for fault in faults(i)]
    if wrong:
        print("\n".join(wrong))
        return 1
    items.sort(key=lambda i: title(i).lower())
    want = {f"{slug(i)}.md": page(i) for i in items} | {"README.md": index(items)}
    have = (
        {p.name: p.read_text(encoding="utf-8") for p in PAGES.glob("*.md")}
        if PAGES.exists()
        else {}
    )
    stale = sorted(name for name in want.keys() | have.keys() if want.get(name) != have.get(name))
    if check:
        print(
            "\n".join(f"out of date: {name}" for name in stale)
            or f"{len(items)} sources, pages up to date"
        )
        return int(bool(stale))
    PAGES.mkdir(parents=True, exist_ok=True)
    for name in stale:
        if name in want:
            (PAGES / name).write_text(want[name], encoding="utf-8")
        else:
            (PAGES / name).unlink()
    print(f"{len(items)} sources, {len(stale)} pages changed")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("map")
    p.add_argument("source")
    p.add_argument("-o", "--output", type=Path, required=True)
    p.add_argument("--ref", default="HEAD")
    p.add_argument("--also", nargs="+", default=[], help="more extensions that hold code")
    p.add_argument(
        "--links",
        type=int,
        default=1500,
        help="look for links only when there are at most this many files",
    )
    p = sub.add_parser("list")
    p.add_argument("map", type=Path)
    p.add_argument("pattern", nargs="?", default=".")
    p = sub.add_parser("read")
    p.add_argument("map", type=Path)
    p.add_argument("ledger", type=Path)
    p.add_argument("paths", nargs="+")
    p = sub.add_parser("find")
    p.add_argument("map", type=Path)
    p.add_argument("pattern")
    p.add_argument("where", nargs="?", default=".")
    p = sub.add_parser("check")
    p.add_argument("map", type=Path)
    p.add_argument("notes", type=Path)
    p.add_argument("ledgers", type=Path, nargs="+")
    p = sub.add_parser("pages")
    p.add_argument("--check", action="store_true")
    a = parser.parse_args(argv)
    if a.command == "pages":
        return pages(a.check)
    if a.command == "map":
        data = make_map(a.source, a.ref, a.links, tuple(a.also))
        a.output.write_text(json.dumps(data, ensure_ascii=False) + "\n", encoding="utf-8")
        size = sum(f["bytes"] for f in data["files"]) // 1000
        print(
            f"{a.source}: {len(data['files'])} files, {size} KB, {len(data['links'])} links;"
            f" left out {data['skipped']}"
        )
        print(f"Not read as text (if one of them is code, add it with --also): {data['other']}")
        return 0
    data = json.loads(a.map.read_text(encoding="utf-8"))
    if a.command == "list":
        for f in sorted(data["files"], key=lambda f: (-f["used_by"], f["path"])):
            if re.search(a.pattern, f["path"]):
                print(f"{f['bytes'] / 1000:8.1f} KB  used by {f['used_by']:3}  {f['path']}")
        return 0
    if a.command == "read":
        read(data, a.ledger, a.paths)
        return 0
    if a.command == "find":
        return find(data, a.pattern, a.where)
    bad = wrong_quotes(data, json.loads(a.notes.read_text(encoding="utf-8"))["claims"])
    share = coverage(data, a.ledgers)
    for path in share["outside"]:
        print(f"not on the map: {path}")
    print(json.dumps(share | {"wrong_quotes": bad}, indent=1, ensure_ascii=False))
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
