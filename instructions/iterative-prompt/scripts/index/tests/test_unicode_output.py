"""Reader CLI regression checks for legacy standard-stream encodings."""
from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


INDEX_ROOT = Path(__file__).resolve().parents[1]
TOOL = INDEX_ROOT / "scripts" / "tool.py"


class UnicodeOutputTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "\u0436\u0443\u0440\u043d\u0430\u043b.prompt.md"
        self.request = "\u041f\u0440\u0438\u0432\u0435\u0442 caf\u00e9 \u6f22\u5b57 \U0001f9ed"
        self.text = f"## UPD1\n\n{self.request}\n"
        self.path.write_bytes(self.text.encode("utf-8"))

    def run_cli(self, encoding: str, *arguments: str) -> subprocess.CompletedProcess[bytes]:
        env = dict(os.environ, PYTHONIOENCODING=f"{encoding}:strict", PYTHONUTF8="0")
        return subprocess.run(
            [sys.executable, str(TOOL), *arguments],
            env=env, capture_output=True, timeout=30,
        )

    def test_output_modes_with_legacy_streams(self) -> None:
        modes = (
            (), ("--json",), ("--content", "--json"), ("--content",),
            ("--full",), ("--hash-only", "--upd", "1"),
        )
        for encoding in ("cp1252", "ascii"):
            for arguments in modes:
                with self.subTest(encoding=encoding, arguments=arguments):
                    result = self.run_cli(encoding, str(self.path), *arguments)
                    self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8"))
                    self.assertEqual(result.stderr, b"")
                    output = result.stdout.decode("utf-8").replace("\r\n", "\n")
                    if "--json" in arguments:
                        document = json.loads(output)
                        self.assertEqual(document["file"], str(self.path))
                        self.assertEqual(document["blocks"][0]["request_preview"], self.request)
                        if "--content" in arguments:
                            self.assertEqual(document["blocks"][0]["content"], self.text)
                    elif "--content" in arguments or "--full" in arguments:
                        self.assertEqual(output, self.text)
                    elif "--hash-only" in arguments:
                        self.assertEqual(output, sha256(self.request.encode("utf-8")).hexdigest() + "\n")
                    else:
                        self.assertIn(self.request, output)
                        self.assertIn(str(self.path), output)
        self.assertEqual(self.path.read_bytes(), self.text.encode("utf-8"))

    def test_unicode_diagnostics_with_legacy_streams(self) -> None:
        missing = self.path.with_name("\u043d\u0435\u0442.prompt.md")
        for encoding in ("cp1252", "ascii"):
            for arguments in ((str(missing),), (str(self.path), "--\u043d\u0435\u0442")):
                with self.subTest(encoding=encoding, arguments=arguments):
                    result = self.run_cli(encoding, *arguments)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, b"")
                    error = result.stderr.decode("utf-8")
                    self.assertIn(arguments[-1], error)
                    self.assertIn("error:", error)
                    self.assertNotIn("Traceback", error)

    def test_import_and_in_memory_streams(self) -> None:
        sys.path.insert(0, str(INDEX_ROOT.parent))
        self.addCleanup(sys.path.remove, str(INDEX_ROOT.parent))
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            from index.scripts.tool import main
            self.assertIs(sys.stdout, stdout)
            self.assertIs(sys.stderr, stderr)
            self.assertEqual(main([str(self.path), "--content"]), 0)
        self.assertEqual(stdout.getvalue(), self.text)
        self.assertEqual(stderr.getvalue(), "")
