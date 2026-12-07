import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[2]
LIFECYCLE = SCRIPTS / "lifecycle/scripts/tool.py"
WRITER = SCRIPTS / "write/scripts/tool.py"
OLD = b"## UPD1\r\n\nOld request.\r\n\n"
ACTIVE = b"## UPD2\n\nActive request.\n\n"
LATER = b"## UPD3\r\n\nLater request.\r\n"


class HelmLogScopeTest(unittest.TestCase):
    def setUp(self):
        fixture = tempfile.TemporaryDirectory()
        self.addCleanup(fixture.cleanup)
        self.root = Path(fixture.name)
        self.log = self.root / "some log.txt"
        self.journal = self.root / "journal/status.jsonl"
        self.env = dict(os.environ, ITERATIVE_PROMPT_AUTOCOMMIT="true", ITERATIVE_PROMPT_TRACE="true",
                        ITERATIVE_PROMPT_STATUS_DIR=str(self.journal.parent), DARK_FACTORY_HOOKS="false",
                        PYTHONUTF8="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

    def run_cli(self, tool, *args, code=0):
        result = subprocess.run([sys.executable, str(tool), *args], cwd=self.root, env=self.env,
                                capture_output=True, encoding="utf-8", check=False)
        self.assertEqual(result.returncode, code, result.stderr)
        return result

    def git(self, *args):
        return subprocess.check_output(["git", "--no-pager", *args], cwd=self.root, env=self.env)

    def seed(self, content=OLD + ACTIVE + LATER):
        self.git("init", "-q")
        for key, value in (("user.name", "Fixture"), ("user.email", "fixture@example.test"),
                           ("core.autocrlf", "false")):
            self.git("config", key, value)
        self.log.write_bytes(content)
        self.git("add", "--", self.log.name)
        self.git("commit", "-qm", "Seed fixture")

    def lifecycle(self, operation, *args, code=0):
        return self.run_cli(LIFECYCLE, operation, "--helm-log", self.log.name, *args, code=code)

    def begin(self, number="UPD2"):
        return json.loads(self.lifecycle("begin", "--upd-id", number).stdout)

    def finish(self, begun, *, code=0):
        start = begun["start"]
        return self.lifecycle(
            "finish", "--upd-id", start["upd-id"], "--upd-line", str(start["upd-line"]),
            "--started-from", start["hash"], "--request-hash", begun["request"]["request_hash"],
            "--result", "Checked.", "--commit-title", "Check scope", code=code,
        )

    def test_cold_begin_loads_the_requested_profile_from_bundled_assembler(self):
        self.seed()
        for channel, flags in (("ide", ()), ("cli", ("--cli",))):
            with self.subTest(channel=channel):
                begun = json.loads(self.lifecycle("begin", "--init", "--upd-id", "UPD2", *flags).stdout)
                self.assertTrue(begun["process"])
                self.assertEqual([row["path"] for row in begun["instructions"]], [
                    "contract/dispatch.md", f"contract/runtime-{channel}.md", "contract/receipt.md",
                ])

    def test_writer_preserves_mixed_bytes(self):
        original = b"\xef\xbb\xbf" + OLD + ACTIVE + LATER
        self.log.write_bytes(original)
        self.run_cli(WRITER, "upd", self.log.name, "--text", "New request.")
        appended = self.log.read_bytes()
        self.assertTrue(appended.startswith(original))
        tail = appended[appended.index(LATER):]
        self.run_cli(WRITER, "result", self.log.name, "--upd", "2", "--text", "Checked.")
        before_tracking = self.log.read_bytes()
        self.assertTrue(before_tracking.startswith(original[:original.index(LATER)]))
        self.assertTrue(before_tracking.endswith(tail))
        self.run_cli(WRITER, "track", self.log.name, "--upd", "2", "--start-hash", "aaa", "--finish-hash", "bbb")
        self.assertEqual(self.log.read_bytes(), before_tracking.replace(
            b"## UPD2\n", b"## UPD2 (tracked: aaa : bbb)\n", 1,
        ))

    def test_init_uses_lf_with_crlf_payload(self):
        payload = self.root / "input.txt"
        payload.write_bytes(b"First\r\nSecond\r\n")
        self.run_cli(WRITER, "init", self.log.name, "--text-file", payload.name)
        self.assertEqual(self.log.read_bytes(), b"## UPD1\n\nFirst\nSecond\n\n")

    def test_diagnose_and_refuse_changes_outside_selected_block(self):
        self.seed()
        begun = self.begin()
        self.log.write_bytes(OLD.replace(b"Old request.\r\n", b"Old request.\n")
                             + ACTIVE + LATER.replace(b"Later request.", b"Edited later request."))
        raw, journal, head, index = (
            self.log.read_bytes(), self.journal.read_bytes(), self.git("rev-parse", "HEAD"),
            (self.root / ".git/index").read_bytes(),
        )
        report = json.loads(self.lifecycle("diagnose", "--upd-id", "UPD2", "--upd-line", "5").stdout)
        self.assertEqual([row["kind"] for row in report[0]["changes"]], ["eol", "text"])
        rejected = self.finish(begun, code=2)
        self.assertIn("EOL-only (index 3; worktree 3)", rejected.stderr)
        self.assertIn("text (index 11; worktree 11)", rejected.stderr)
        self.assertIn("outside UPD2", rejected.stderr)
        self.assertFalse(rejected.stdout)
        self.assertEqual(self.log.read_bytes(), raw)
        self.assertEqual(self.journal.read_bytes(), journal)
        self.assertEqual(self.git("rev-parse", "HEAD"), head)
        self.assertEqual((self.root / ".git/index").read_bytes(), index)

    def test_finish_commits_only_clean_scope(self):
        self.seed()
        self.log.write_bytes(OLD + ACTIVE.replace(b"Active request.", b"Amended request.") + LATER)
        head = self.git("rev-parse", "HEAD")
        result = json.loads(self.finish(self.begin()).stdout)
        self.assertEqual(self.git("rev-parse", "HEAD^"), head)
        self.assertEqual(result["commits"][0]["commit"].encode(), self.git("rev-parse", "HEAD").strip())
        self.assertEqual(set(self.git("diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD").splitlines()),
                         {self.log.name.encode(), b"journal/status.jsonl"})
        self.assertTrue(self.log.read_bytes().startswith(OLD))
        self.assertTrue(self.log.read_bytes().endswith(LATER))
        self.assertEqual(self.git("status", "--porcelain"), b"")

    def test_finish_also_refuses_pure_eol_edits_without_conversion(self):
        self.seed()
        begun = self.begin()
        changed = OLD.replace(b"\r\n", b"\n") + ACTIVE + LATER
        self.log.write_bytes(changed)
        journal = self.journal.read_bytes()
        rejected = self.finish(begun, code=2)
        self.assertIn("EOL-only", rejected.stderr)
        self.assertEqual(self.log.read_bytes(), changed)
        self.assertEqual(self.journal.read_bytes(), journal)
        self.assertFalse(self.git("diff", "--cached", "--name-only"))

    def test_finish_accepts_new_upd_after_unterminated_line(self):
        self.seed(b"## UPD1\n\nExisting work.")
        begun = json.loads(self.lifecycle("begin", "--message", "New request.").stdout)
        self.finish(begun)
        self.assertEqual(self.git("status", "--porcelain"), b"")

    def test_existing_git_checkout_conversion_does_not_block_finish(self):
        baseline = (OLD + ACTIVE + LATER).replace(b"\r\n", b"\n")
        self.seed(baseline)
        attributes = self.root / ".gitattributes"
        attributes.write_bytes(b"*.txt text eol=crlf\n")
        self.git("add", "--", attributes.name)
        self.git("commit", "-qm", "Configure checkout")
        self.log.write_bytes(baseline.replace(b"Active request.", b"Amended request.").replace(b"\n", b"\r\n"))
        self.finish(self.begin())
        committed = self.git("show", f"HEAD:{self.log.name}")
        self.assertTrue(committed.startswith(OLD.replace(b"\r\n", b"\n")))
        self.assertTrue(committed.endswith(LATER.replace(b"\r\n", b"\n")))
        self.assertNotIn(b"\r", committed)

    def test_diagnose_multiple_explicit_logs_without_staging(self):
        self.seed()
        other = self.root / "other.md"
        other.write_bytes(b"## UPD1\n\nPending.\n")
        report = json.loads(self.lifecycle("diagnose", "--helm-log", other.name).stdout)
        self.assertEqual([row["tracked"] for row in report], [True, False])
        self.assertEqual(report[0]["changes"], [])
        self.assertEqual(report[1]["changes"], [
            {"kind": "text", "index": [1, 0], "worktree": [1, 3]},
        ])
        self.assertFalse(self.git("diff", "--cached", "--name-only"))
        self.assertFalse(self.journal.exists())


if __name__ == "__main__":
    unittest.main()
