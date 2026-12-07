"""Shared helm naming without changing lifecycle defaults."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from status.scripts.tool import helm_name


class HelmNameTests(unittest.TestCase):
    def test_helm_names_keep_lifecycle_defaults(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / ".git").write_text("gitdir: elsewhere", encoding="utf-8")
            for name in ("main.prompt.md", "main.analysis.md"):
                path = root / "confluence-cli" / "work" / name
                self.assertEqual(helm_name(path), "confluence-cli_main")
                self.assertEqual(helm_name(path, root=root, include_filename=False), "confluence-cli")
            self.assertIsNone(helm_name(None))

    def test_explicit_root_and_filtered_folders(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            for relative, expected in (
                ("confluence-cli/work/main.prompt.md", "confluence-cli"),
                (".dark-factory/work/area/main.prompt.md", "area"),
                ("work/main.prompt.md", "main"),
                ("main.prompt.md", "main"),
                ("work/area/nested/main.prompt.md", "area_nested"),
            ):
                with self.subTest(relative=relative):
                    self.assertEqual(helm_name(relative, root=root, include_filename=False), expected)
            with self.assertRaises(ValueError):
                helm_name(root.parent / "outside.prompt.md", root=root)
            with self.assertRaises(ValueError):
                helm_name("main.prompt.md", root="relative")

    def test_no_git_fallback_is_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertEqual(helm_name(root / "area" / "work" / "main.prompt.md"), "area_main")
            self.assertEqual(helm_name(root / "work" / "area" / "main.prompt.md"), "area_main")
            self.assertEqual(helm_name(root / "area" / "main.prompt.md"), "area_main")


if __name__ == "__main__":
    unittest.main()
