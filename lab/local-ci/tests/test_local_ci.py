import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

RUNNER = Path(__file__).resolve().parents[1] / "local_ci.py"
FIXTURE_ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
FIXTURE_ENV.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)


class LocalCI(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.git("init")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        self.contract(
            [
                sys.executable,
                "-c",
                "from pathlib import Path; assert Path('value').read_text()=='good'",
            ]
        )
        (self.repo / "value").write_text("good")
        self.save()

    def git(self, *args, check=True):
        p = subprocess.run(
            ["git", "-C", str(self.repo), *args], text=True, capture_output=True, env=FIXTURE_ENV
        )
        if check and p.returncode:
            self.fail(p.stderr)
        return p.stdout.strip()

    def contract(self, argv, **extra):
        (self.repo / ".local-ci.json").write_text(
            json.dumps({"version": 1, "steps": [{"id": "test", "argv": argv, **extra}]})
        )

    def save(self):
        self.git("add", ".")
        self.git("commit", "-m", "fixture")
        return self.git("rev-parse", "HEAD")

    def run_ci(self, *args, env=None):
        receipt = self.root / "receipt.json"
        p = subprocess.run(
            [
                sys.executable,
                str(RUNNER),
                "--repo",
                str(self.repo),
                "--output",
                str(receipt),
                *args,
            ],
            text=True,
            capture_output=True,
            env=FIXTURE_ENV if env is None else env,
        )
        return p.returncode, json.loads(receipt.read_text())

    def test_clean_commit_ignores_dirty_workspace(self):
        head = self.git("rev-parse", "HEAD")
        (self.repo / "value").write_text("bad")
        code, report = self.run_ci()
        self.assertEqual(code, 0)
        self.assertEqual(report["commit"], head)
        self.assertEqual((self.repo / "value").read_text(), "bad")

    def test_failed_commit_not_certified_by_good_workspace(self):
        (self.repo / "value").write_text("bad")
        self.save()
        (self.repo / "value").write_text("good")
        code, report = self.run_ci()
        self.assertEqual(code, 1)
        self.assertEqual(report["checks"][0]["status"], "failed")

    def test_duplicate_command_key_fails_closed(self):
        (self.repo / ".local-ci.json").write_text(
            '{"version":1,"steps":[{"id":"test",'
            '"argv":["python3","-c","raise SystemExit(1)"],'
            '"argv":["python3","-c","pass"]}]}'
        )
        self.save()
        code, report = self.run_ci()
        self.assertEqual(code, 1)
        self.assertEqual(report["checks"], [])
        self.assertIn("Duplicate contract key", report["error"])

    def test_push_event_is_propagated(self):
        self.contract(
            [
                sys.executable,
                "-c",
                "import os;assert os.environ['LOCAL_CI_EVENT']=='push';"
                "assert os.environ['LOCAL_CI_BASE']==''",
            ]
        )
        self.save()
        code, report = self.run_ci()
        self.assertEqual(code, 0)
        self.assertEqual(report["event"], "push")

    def test_missing_command_fails_closed(self):
        self.contract(["local-ci-command-does-not-exist"])
        self.save()
        code, report = self.run_ci()
        self.assertEqual(code, 1)
        self.assertIn("error", report["checks"][0])

    def test_invalid_contract_and_ref_fail(self):
        (self.repo / ".local-ci.json").write_text('{"version":1,"steps":[]}')
        self.save()
        self.assertEqual(self.run_ci()[0], 1)
        self.assertEqual(self.run_ci("--ref", "nonexistent")[0], 1)

    def test_explicit_empty_revision_or_base_fails_closed(self):
        for arguments in [("--ref", ""), ("--base", ""), ("--staged", "--base", "")]:
            with self.subTest(arguments=arguments):
                code, report = self.run_ci(*arguments)
                self.assertNotEqual(code, 0)
                self.assertEqual(report["status"], "failed")
                self.assertEqual(report["checks"], [])

    def test_git_environment_cannot_redirect_snapshot(self):
        env = os.environ.copy()
        env.update(GIT_DIR=str(self.repo / ".git"), GIT_WORK_TREE=str(self.repo))
        (self.repo / "value").write_text("bad")
        self.assertEqual(self.run_ci(env=env)[0], 0)
        self.assertEqual((self.repo / "value").read_text(), "bad")

    def test_staged_mutation_inside_check_fails(self):
        self.contract(
            [
                sys.executable,
                "-c",
                "from pathlib import Path; import subprocess; "
                "Path('value').write_text('changed'); "
                "subprocess.run(['git','add','value'],check=True)",
            ]
        )
        self.save()
        code, report = self.run_ci()
        self.assertEqual(code, 1)
        self.assertIn("changed tracked", report["checks"][0]["error"])

    def test_timeout_stops_descendants(self):
        if os.name != "posix":
            self.skipTest("Process-tree assertion currently POSIX only")
        marker = self.root / "child-survived"
        child = (
            "import time;from pathlib import Path;time.sleep(.6);Path("
            + repr(str(marker))
            + ").write_text('alive')"
        )
        parent = (
            "import subprocess,time;subprocess.Popen(["
            + repr(sys.executable)
            + ",' -c'.strip(),"
            + repr(child)
            + "]);time.sleep(10)"
        )
        self.contract([sys.executable, "-c", parent], timeout_seconds=0.2)
        self.save()
        self.assertEqual(self.run_ci()[0], 1)
        time.sleep(0.7)
        self.assertFalse(marker.exists())

    def test_invalid_pre_push_deletion_rejected(self):
        p = subprocess.run(
            [
                sys.executable,
                str(RUNNER),
                "--repo",
                str(self.repo),
                "--pre-push",
                "--output",
                str(self.root / "receipts"),
            ],
            input="bad-ref " + "0" * 40 + " bad-remote not-a-sha\n",
            text=True,
            capture_output=True,
        )
        self.assertEqual(p.returncode, 1)

    def test_push_of_a_relative_revision_or_a_hash(self):
        sha = subprocess.run(
            ["git", "-C", str(self.repo), "rev-parse", "HEAD"],
            text=True,
            capture_output=True,
            env=FIXTURE_ENV,
        ).stdout.strip()
        for typed in ("HEAD~0", sha):
            with self.subTest(typed=typed):
                result = subprocess.run(
                    [
                        sys.executable,
                        str(RUNNER),
                        "--repo",
                        str(self.repo),
                        "--pre-push",
                        "--output",
                        str(self.root / "receipts"),
                    ],
                    input=f"{typed} {sha} refs/heads/topic {'0' * 40}\n",
                    text=True,
                    capture_output=True,
                    env=FIXTURE_ENV,
                )
                self.assertNotIn("Invalid", result.stdout)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_malformed_deletion_with_valid_remote_rejected(self):
        for local_ref, local_oid, remote_oid in [
            ("refs/heads/topic", "0" * 40, "1" * 40),
            ("(delete)", "0" * 40, "0" * 40),
            ("(delete)", "1" * 40, "1" * 40),
        ]:
            with self.subTest(local_ref=local_ref, local_oid=local_oid, remote_oid=remote_oid):
                result = subprocess.run(
                    [
                        sys.executable,
                        str(RUNNER),
                        "--repo",
                        str(self.repo),
                        "--pre-push",
                        "--output",
                        str(self.root / "receipts"),
                    ],
                    input=f"{local_ref} {local_oid} refs/heads/topic {remote_oid}\n",
                    text=True,
                    capture_output=True,
                    env=FIXTURE_ENV,
                )
                self.assertEqual(result.returncode, 1)
                self.assertIn("Invalid Git", result.stdout)
                self.assertFalse((self.root / "receipts").exists())

    def test_background_process_after_success_rejected(self):
        if os.name != "posix":
            self.skipTest("POSIX process group containment")
        marker = self.root / "child-survived"
        child = (
            "import time;from pathlib import Path;time.sleep(.6);Path("
            + repr(str(marker))
            + ").write_text('alive')"
        )
        parent = (
            "import subprocess;subprocess.Popen(["
            + repr(sys.executable)
            + ",' -c'.strip(),"
            + repr(child)
            + "])"
        )
        self.contract([sys.executable, "-c", parent])
        self.save()
        code, report = self.run_ci()
        self.assertEqual(code, 1)
        self.assertIn("background", report["checks"][0]["error"])
        time.sleep(0.7)
        self.assertFalse(marker.exists())

    def test_first_commit_staged_snapshot(self):
        self.repo = self.root / "first-commit"
        self.repo.mkdir()
        self.git("init")
        self.contract([sys.executable, "-c", "assert True"])
        self.git("add", ".")
        self.assertEqual(self.run_ci("--staged")[0], 0)
        head = subprocess.run(
            ["git", "-C", str(self.repo), "rev-parse", "--verify", "HEAD"],
            capture_output=True,
            env=FIXTURE_ENV,
        )
        self.assertNotEqual(head.returncode, 0)

    def test_node_project_uses_same_contract(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("Node prerequisite not installed")
        self.contract(
            [node, "-e", "if(require('fs').readFileSync('value','utf8') !== 'good')process.exit(1)"]
        )
        self.save()
        self.assertEqual(self.run_ci()[0], 0)
        (self.repo / "value").write_text("bad")
        self.save()
        self.assertEqual(self.run_ci()[0], 1)

    def test_cancellation_writes_failed_receipt(self):
        if os.name != "posix":
            self.skipTest("POSIX signal fixture")
        started = self.root / "started"
        code = (
            "from pathlib import Path;import time;Path("
            + repr(str(started))
            + ").write_text('yes');time.sleep(10)"
        )
        self.contract([sys.executable, "-c", code])
        self.save()
        receipt = self.root / "cancel.json"
        process = subprocess.Popen(
            [sys.executable, str(RUNNER), "--repo", str(self.repo), "--output", str(receipt)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.addCleanup(lambda: process.kill() if process.poll() is None else None)
        deadline = time.monotonic() + 5
        while not started.exists() and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertTrue(started.exists())
        process.terminate()
        process.communicate(timeout=5)
        self.assertEqual(process.returncode, 130)
        self.assertEqual(json.loads(receipt.read_text())["status"], "cancelled")

    def test_fixtures_preserve_foreign_git_context(self):
        foreign = self.root / "foreign"
        foreign.mkdir()
        subprocess.run(
            ["git", "-C", str(foreign), "init"], env=FIXTURE_ENV, capture_output=True, check=True
        )
        config = foreign / ".git/config"
        before = config.read_bytes()
        env = os.environ.copy()
        env.update(
            GIT_DIR=str(foreign / ".git"),
            GIT_WORK_TREE=str(foreign),
            PYTHONPATH=str(Path(__file__).resolve().parent),
        )
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "unittest",
                "test_local_ci.LocalCI.test_clean_commit_ignores_dirty_workspace",
            ],
            env=env,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(config.read_bytes(), before)

    def test_timeout_fails(self):
        self.contract([sys.executable, "-c", "import time;time.sleep(10)"], timeout_seconds=0.05)
        self.save()
        code, report = self.run_ci()
        self.assertEqual(code, 1)
        self.assertEqual(report["checks"][0]["error"], "timeout")

    def test_tracked_source_mutation_rejected(self):
        self.contract(
            [sys.executable, "-c", "from pathlib import Path;Path('value').write_text('changed')"]
        )
        self.save()
        code, report = self.run_ci()
        self.assertEqual(code, 1)
        self.assertIn("changed tracked", report["checks"][0]["error"])

    def test_pr_tests_merged_tree(self):
        base = self.git("rev-parse", "HEAD")
        self.git("checkout", "-b", "feature")
        (self.repo / "feature").write_text("yes")
        tip = self.save()
        self.git("checkout", "--detach", base)
        (self.repo / "base").write_text("yes")
        self.contract(
            [
                sys.executable,
                "-c",
                (
                    "from pathlib import Path; "
                    "assert Path('feature').exists() and Path('base').exists(); "
                    "import os; assert os.environ['LOCAL_CI_EVENT']=='pull_request'; "
                    "assert os.environ['LOCAL_CI_BASE']"
                ),
            ]
        )
        new_base = self.save()
        code, report = self.run_ci("--ref", tip, "--base", new_base)
        self.assertEqual(code, 0, report)
        self.assertEqual(report["base"], new_base)
        self.assertNotEqual(report["tree"], self.git("rev-parse", tip + "^{tree}"))

    def test_staged_snapshot_ignores_unstaged_fix(self):
        (self.repo / "value").write_text("bad")
        self.git("add", "value")
        (self.repo / "value").write_text("good")
        head = self.git("rev-parse", "HEAD")
        code, report = self.run_ci("--staged")
        self.assertEqual(code, 1)
        self.assertEqual(report["source"], "index")
        self.assertEqual(self.git("rev-parse", "HEAD"), head)
        self.assertEqual((self.repo / "value").read_text(), "good")

    def test_pre_commit_real_hook_validates_index(self):
        if sys.platform == "win32":
            self.skipTest("Shell hook fixture not yet exercised on Windows")
        receipt = self.root / "pre-commit.json"
        hook = self.repo / ".git/hooks/pre-commit"
        hook.write_text(
            "#!/bin/sh\nexec "
            + " ".join(
                shlex.quote(arg)
                for arg in [
                    sys.executable,
                    str(RUNNER),
                    "--repo",
                    str(self.repo),
                    "--staged",
                    "--output",
                    str(receipt),
                ]
            )
            + "\n"
        )
        hook.chmod(0o755)
        original = self.git("rev-parse", "HEAD")
        (self.repo / "value").write_text("bad")
        self.git("add", "value")
        (self.repo / "value").write_text("good")
        rejected = subprocess.run(
            ["git", "-C", str(self.repo), "commit", "-m", "must fail"],
            capture_output=True,
            env=FIXTURE_ENV,
        )
        self.assertNotEqual(rejected.returncode, 0)
        self.assertEqual(self.git("rev-parse", "HEAD"), original)
        self.assertEqual(json.loads(receipt.read_text())["status"], "failed")
        (self.repo / "new-file").write_text("staged addition")
        self.git("add", "value", "new-file")
        expected_tree = self.git("write-tree")
        (self.repo / "value").write_text("bad")
        self.git("commit", "-m", "valid index with dirty workspace")
        report = json.loads(receipt.read_text())
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["source"], "index")
        self.assertEqual(report["tree"], expected_tree)
        self.assertEqual(self.git("rev-parse", "HEAD^{tree}"), expected_tree)
        self.assertEqual(self.git("show", "HEAD:value"), "good")
        self.assertEqual((self.repo / "value").read_text(), "bad")

    def test_pre_push_real_local_remote(self):
        if sys.platform == "win32":
            self.skipTest("Shell hook fixture not yet exercised on Windows")
        remote = self.root / "remote.git"
        subprocess.run(
            ["git", "init", "--bare", str(remote)], check=True, capture_output=True, env=FIXTURE_ENV
        )
        hook = self.repo / ".git/hooks/pre-push"
        hook.write_text(
            '#!/bin/sh\nexec "'
            + sys.executable
            + '" "'
            + str(RUNNER)
            + '" --repo . --pre-push --output "'
            + str(self.root / "receipts")
            + '"\n'
        )
        hook.chmod(0o755)
        self.git("remote", "add", "origin", str(remote))
        self.git("push", "origin", "HEAD:refs/heads/verified")
        accepted = self.git("rev-parse", "HEAD")
        (self.repo / "value").write_text("bad")
        self.save()
        pushed = subprocess.run(
            ["git", "-C", str(self.repo), "push", "origin", "HEAD:refs/heads/verified"],
            capture_output=True,
            env=FIXTURE_ENV,
        )
        self.assertNotEqual(pushed.returncode, 0)
        actual = subprocess.check_output(
            ["git", "-C", str(remote), "rev-parse", "refs/heads/verified"],
            text=True,
            env=FIXTURE_ENV,
        ).strip()
        self.assertEqual(actual, accepted)
        # Deleted refs have no source commit; they must not run the failing check.
        self.git("push", "origin", ":refs/heads/verified")
        remaining = subprocess.run(
            ["git", "-C", str(remote), "show-ref", "--verify", "refs/heads/verified"],
            capture_output=True,
            env=FIXTURE_ENV,
        )
        self.assertNotEqual(remaining.returncode, 0)

    def test_pr_conflict_does_not_execute_checks(self):
        base = self.git("rev-parse", "HEAD")
        self.git("checkout", "-b", "feature")
        (self.repo / "value").write_text("feature")
        tip = self.save()
        self.git("checkout", "--detach", base)
        (self.repo / "value").write_text("base")
        new_base = self.save()
        code, report = self.run_ci("--ref", tip, "--base", new_base)
        self.assertEqual(code, 1)
        self.assertEqual(report["checks"], [])


if __name__ == "__main__":
    unittest.main()
