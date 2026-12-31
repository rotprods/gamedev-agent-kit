#!/usr/bin/env python3
"""Dependency-free, commit-bound local checks. Python 3.10+ and Git."""

import argparse
import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def git(repo, *args, index_context=False):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_LFS_SKIP_SMUDGE="1")
    if index_context and "GIT_INDEX_FILE" in os.environ:
        env["GIT_INDEX_FILE"] = os.environ["GIT_INDEX_FILE"]
    result = subprocess.run(
        ["git", "-c", "core.hooksPath=/dev/null", "-C", str(repo), *args],
        text=True,
        capture_output=True,
        env=env,
    )
    if result.returncode:
        raise ValueError(result.stderr.strip() or "Git failed")
    return result.stdout.strip()


def commit(repo, ref):
    return git(repo, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate contract key: {key}")
        result[key] = value
    return result


def load_contract(path):
    data = json.loads(path.read_text(), object_pairs_hook=unique_object)
    if (
        not isinstance(data, dict)
        or set(data) != {"version", "steps"}
        or type(data["version"]) is not int
        or data["version"] != 1
    ):
        raise ValueError("Contract requires version=1 and steps only")
    if not isinstance(data["steps"], list) or not data["steps"]:
        raise ValueError("At least one check is required")
    names = set()
    for step in data["steps"]:
        if not isinstance(step, dict) or set(step) - {"id", "argv", "timeout_seconds"}:
            raise ValueError("Unsupported check fields")
        name, argv = step.get("id"), step.get("argv")
        if not isinstance(name, str) or not name or name in names:
            raise ValueError("Check ids must be nonempty and unique")
        if (
            not isinstance(argv, list)
            or not argv
            or any(not isinstance(x, str) or not x for x in argv)
        ):
            raise ValueError("argv must be a nonempty list of nonempty strings")
        timeout = step.get("timeout_seconds", 300)
        if (
            isinstance(timeout, bool)
            or not isinstance(timeout, (int, float))
            or not 0 < timeout <= 86400
        ):
            raise ValueError("timeout_seconds must be >0 and <=86400")
        names.add(name)
    return data


def stop_process(process):
    if os.name == "posix":
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    else:
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], capture_output=True)
        if process.poll() is None:
            process.kill()


def run(args):
    repo = Path(args.repo).resolve()
    report = {
        "version": 1,
        "status": "failed",
        "checks": [],
        "backend": "native",
        "event": "pull_request" if args.base is not None else "push",
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    try:
        if args.ref == "" or args.base == "":
            raise ValueError("Explicit revision and base must not be empty")
        if args.staged:
            if args.base:
                raise ValueError("Staged snapshot cannot be combined with PR base")
            tree = git(repo, "write-tree", index_context=True)
            tip = git(
                repo,
                "-c",
                "user.name=Local CI",
                "-c",
                "user.email=local-ci@example.invalid",
                "commit-tree",
                tree,
                "-m",
                "Temporary staged CI snapshot (no branch updated)",
            )
        else:
            tip = commit(repo, args.ref if args.ref is not None else "HEAD")
        report["source"] = "index" if args.staged else "commit"
        base = commit(repo, args.base) if args.base else None
        report.update(commit=tip, base=base)
        with tempfile.TemporaryDirectory(prefix="local-ci-") as directory:
            checkout = Path(directory) / "checkout"
            # Local object copy only; no network, source hooks or worktree mutation.
            git(repo, "clone", "--no-hardlinks", "--no-checkout", "--", str(repo), str(checkout))
            git(checkout, "checkout", "--detach", base or tip)
            if base:
                git(
                    checkout,
                    "-c",
                    "user.name=Local CI",
                    "-c",
                    "user.email=local-ci@example.invalid",
                    "merge",
                    "--no-commit",
                    "--no-ff",
                    tip,
                )
            report["tree"] = git(checkout, "write-tree")
            initial_head = git(checkout, "rev-parse", "HEAD")
            contract_path = checkout / ".local-ci.json"
            if contract_path.is_symlink():
                raise ValueError("Contract must be a regular file in the snapshot")
            contract = load_contract(contract_path)
            report["contract_sha256"] = hashlib.sha256(contract_path.read_bytes()).hexdigest()
            env = {
                k: v
                for k, v in os.environ.items()
                if not k.startswith("GIT_")
                and k not in {"PYTHONPATH", "PYTHONHOME", "NODE_PATH", "CI_LOCAL_DRY_RUN"}
            }
            env.update(
                CI="true",
                LOCAL_CI_COMMIT=tip,
                LOCAL_CI_TREE=report["tree"],
                LOCAL_CI_EVENT=report["event"],
                LOCAL_CI_BASE=base or "",
            )
            # The project explicitly chooses its executable commands. No implicit install.
            for step in contract["steps"]:
                started = time.monotonic()
                result = {"id": step["id"], "status": "failed"}
                try:
                    process = subprocess.Popen(
                        step["argv"], cwd=checkout, env=env, start_new_session=os.name == "posix"
                    )
                    try:
                        code = process.wait(timeout=step.get("timeout_seconds", 300))
                    except (subprocess.TimeoutExpired, KeyboardInterrupt):
                        stop_process(process)
                        process.wait()
                        raise
                    if os.name == "posix":
                        try:
                            os.killpg(process.pid, 0)
                        except ProcessLookupError:
                            pass
                        else:
                            os.killpg(process.pid, signal.SIGKILL)
                            raise ValueError("check left background processes")
                    result["exit_code"] = code
                    if code == 0:
                        result["status"] = "passed"
                except subprocess.TimeoutExpired:
                    result["error"] = "timeout"
                except (OSError, ValueError) as error:
                    result["error"] = str(error)
                result["seconds"] = round(time.monotonic() - started, 3)
                report["checks"].append(result)
                if (
                    git(checkout, "diff", "--name-only")
                    or git(checkout, "write-tree") != report["tree"]
                    or git(checkout, "rev-parse", "HEAD") != initial_head
                ):
                    result.update(status="failed", error="check changed tracked source files")
                if result["status"] != "passed":
                    break
            if len(report["checks"]) == len(contract["steps"]) and all(
                x["status"] == "passed" for x in report["checks"]
            ):
                report["status"] = "passed"
    except KeyboardInterrupt:
        report.update(status="cancelled", error="interrupted")
    except (ValueError, OSError, json.JSONDecodeError, TypeError) as error:
        report["error"] = str(error)
    destination = Path(args.output).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=destination.parent, delete=False) as output:
        json.dump(report, output, indent=2)
        output.write("\n")
        temporary = output.name
    os.replace(temporary, destination)
    print(f"Local CI: {report['status']} — {destination}")
    if report["status"] == "cancelled":
        return 130
    return 0 if report["status"] == "passed" else 1


def valid_ref(value):
    if value == "HEAD":
        return True
    if not value.startswith("refs/"):
        return False
    result = subprocess.run(["git", "check-ref-format", value], capture_output=True)
    return result.returncode == 0


def interrupt(_signum, _frame):
    raise KeyboardInterrupt


def main():
    signal.signal(signal.SIGTERM, interrupt)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".")
    revisions = parser.add_mutually_exclusive_group()
    revisions.add_argument("--ref", help="Committed revision (default HEAD)")
    revisions.add_argument("--staged", action="store_true", help="Validate index before committing")
    revisions.add_argument("--pre-push", action="store_true", help="Read Git hook updates on stdin")
    parser.add_argument("--base", help="Validate the local merge of base + ref (PR simulation)")
    parser.add_argument("--output", required=True, help="JSON receipt destination")
    args = parser.parse_args()
    if args.pre_push:
        destination = Path(args.output)
        for line in sys.stdin:
            fields = line.split()
            if len(fields) != 4:
                print("Invalid Git pre-push input")
                return 1
            sha = fields[1]
            if not valid_ref(fields[2]):
                print("Invalid Git ref")
                return 1
            if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", fields[3]):
                print("Invalid remote object id")
                return 1
            if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", sha):
                print("Invalid Git object id")
                return 1
            if set(sha) == {"0"}:
                if fields[0] != "(delete)" or set(fields[3]) == {"0"}:
                    print("Invalid Git deletion input")
                    return 1
                continue  # Deleted ref has no candidate to validate.
            if fields[0] == "(delete)":
                print("Invalid Git deletion input")
                return 1
            # fields[0] is what the person typed (HEAD~1, a hash): only the object id is used.
            args.ref = sha
            args.output = str(destination / (sha + ".json"))
            if run(args):
                return 1
        return 0
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
