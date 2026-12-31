# Run your checks on what you commit, not on your working folder

A hook that runs tests in your folder also sees files that you did not commit. `local_ci.py` (standard
library, Python 3.10+ and Git) makes a temporary clone of one commit, of the staged files, or of the merge of
a branch with its base, runs your commands there and writes a JSON receipt.

`.local-ci.json`, committed in your project:

```json
{"version": 1, "steps": [{"id": "tests", "argv": ["python3", "-m", "unittest"], "timeout_seconds": 300}]}
```

    python3 local_ci.py --repo . --ref HEAD --output /tmp/ci.json
    python3 local_ci.py --repo . --staged --output /tmp/ci.json
    python3 local_ci.py --repo . --ref my-branch --base main --output /tmp/ci.json

In a `pre-push` hook: `exec python3 /path/local_ci.py --repo . --pre-push --output /path/receipts`.

## Limits

- It is **not a sandbox**: the commands have your permissions. Use it on code that you trust.
- Submodules, LFS files and installed dependencies are not copied.
- It does not run GitHub Actions YAML, and a hook can be skipped with `--no-verify`.

## State

24 tests pass on Linux (Python 3.13). The project they come from recorded them on macOS too. Windows: not tested.

    python3 -m unittest discover -s tests
