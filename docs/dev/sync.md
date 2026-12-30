# What to update after a change

`scripts/sync_docs.py` writes the parts of the documents that can be read from the files. `scripts/ci_local.sh`
runs it with `--check` and fails if something is missing.

| You change | It writes | You write, and the check asks for it |
|---|---|---|
| a lesson in `learnings/` | the index in `learnings/README.md`, the number of lessons, and the last five in `README.md` | a line in `CHANGELOG.md` |
| a skill | the number in `README.md` | its row in `README.md` and a line in `CHANGELOG.md` |
| a guide in `docs/guides/` | the menu in `mkdocs.yml`, and the lists in `docs/index.md` and `docs/guides/README.md` | a line in `CHANGELOG.md` |
| a plugin or a template | nothing | a line in `CHANGELOG.md` |
| a folder at the top | nothing | its row in `AGENTS.md` |
| a project in `upstream/` | the number of tools, after `python3 scripts/extract_tools.py` | nothing |

No check covers these. Look at them yourself:

| You change | Update |
|---|---|
| a project in `upstream/`, or anything made by somebody else | `THIRD_PARTY_NOTICES.md` |
| something finished, or something that you found missing | `ROADMAP.md` |
| a page in `docs/` that is not a guide | the menu in `mkdocs.yml` |
| the code in `lab/room-kit/` | run `bash lab/room-kit/tools/gate.sh`, which takes about a minute. If the state changes, update its README |

## When it runs

`bash scripts/install_local_ci_hook.sh` installs two hooks in your copy:

- **Before each commit** it writes the documents. If one changed, the commit stops so that you can add it.
- **Before each push** it runs every check.

If your git has `core.hooksPath` set, it ignores the hooks of each repository. The installer says so and installs
nothing. Run the two commands yourself.

## Add a block

Put `<!-- auto:name -->` and `<!-- /auto:name -->` in the document, and add the name to `TARGETS` and `blocks()` in
the script. If the text goes on in the same line, do not start the line with the mark: Markdown would show the
rest of it as plain text.
