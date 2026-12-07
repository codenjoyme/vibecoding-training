"""Check the generated Iterative Prompt entrypoints and the IDE copies."""
import json
from hashlib import sha256
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import yaml


BRICK = Path(__file__).resolve().parents[1]
WORKSPACE = BRICK.parents[1]
ENTRYPOINTS = {"agent": "agent/iterative-prompt.agent.md", "skill": "SKILL.md"}


class IdeEntrypointTest(unittest.TestCase):
    def test_workspace_uses_the_owner_instructions(self):
        source = BRICK / ENTRYPOINTS["agent"]
        installed = WORKSPACE / ".github/agents/iterative-prompt.agent.md"
        self.assertEqual(source.read_text(encoding="utf-8"), installed.read_text(encoding="utf-8"))

    def test_full_and_thin_builds_from_another_directory(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            brick = root / BRICK.name
            for name in ("assembly", "contract"):
                shutil.copytree(BRICK / name, brick / name)
            (brick / "agent").mkdir()
            assembler = Path("scripts/assemble/scripts/tool.py")
            (brick / assembler).parent.mkdir(parents=True)
            shutil.copyfile(BRICK / assembler, brick / assembler)

            def build(mode):
                subprocess.run(
                    ["pwsh", "-NoProfile", "-File", str(brick / "assembly" / f"build-{mode}.ps1")],
                    cwd=root, check=True, capture_output=True,
                )
                return {profile: (brick / path).read_text(encoding="utf-8")
                        for profile, path in ENTRYPOINTS.items()}

            full = build("full")
            self.assertEqual(full, build("full"))
            thin = build("thin")
            self.assertEqual(thin, build("thin"))
            for profile, path in ENTRYPOINTS.items():
                with self.subTest(profile=profile):
                    opened, metadata, _ = thin[profile].split("---\n", 2)
                    self.assertEqual(opened, "")
                    self.assertEqual(yaml.safe_load(metadata)["name"], "iterative-prompt")
                    self.assertEqual(thin[profile], (BRICK / path).read_text(encoding="utf-8"))
                    self.assertTrue(full[profile].startswith("---\n" + metadata + "---\n"))
                    self.assertIn("\n# Iterative Prompt", full[profile])
                    self.assertNotIn("<!-- artifact -->", full[profile])
                    expected_link = "../SKILL.md" if profile == "agent" else "contract/runtime-ide.md"
                    self.assertIn(f"]({expected_link})", full[profile])
                    command, = re.findall(r"^python (.+)$", thin[profile], re.MULTILINE)
                    if profile == "agent":
                        self.assertIn('lifecycle/scripts/tool.py" begin --init', command)
                        self.assertIn("one `finish`", thin[profile])
                        self.assertNotIn("context-assembler", thin[profile])
                        continue
                    tool, config = re.findall(r'"([^"]+)"', command)
                    self.assertTrue(command.endswith(" --profile skill --format markdown"))
                    replace_base = lambda value: str(root / value.removeprefix("{{BASE}}/"))
                    output = subprocess.check_output(
                        [sys.executable, "-B", replace_base(tool), "--config", replace_base(config),
                         "--profile", profile, "--format", "markdown"], cwd=root,
                    ).decode("utf-8")
                    self.assertTrue(output.startswith("<!-- artifact -->"))
                    self.assertIn("# Iterative Prompt", output)
                    self.assertIn("begin", output)
                    self.assertNotIn("Historical dispatch with separate tools", output)
                    self.assertEqual((brick / path).read_text(encoding="utf-8"), thin[profile])
            self.assertEqual(full, build("full"))

    def test_cold_ide_and_cli_load_contracts_not_generated_files(self):
        cli = [sys.executable, "-B", str(BRICK / "scripts/lifecycle/scripts/tool.py")]
        config = yaml.safe_load((BRICK / "assembly/config.yaml").read_text(encoding="utf-8"))
        with TemporaryDirectory() as temp:
            env = dict(os.environ, ITERATIVE_PROMPT_AUTOCOMMIT="true", ITERATIVE_PROMPT_TRACE="true",
                       ITERATIVE_PROMPT_STATUS_DIR="journal", DARK_FACTORY_HOOKS="false",
                       GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.com",
                       GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.com")
            def git(*args):
                return subprocess.check_output(["git", *args], cwd=temp, env=env)

            git("init", "--quiet")
            git("config", "core.autocrlf", "false")
            for channel, flags in (("ide", []), ("cli", ["--cli"])):
                log = Path(temp) / f"{channel}.prompt.md"
                log.write_text("## UPD1\n\nFixture task.\n\ngo\n", encoding="utf-8")
                git("add", "--", log.name)
                git("commit", "--quiet", "-m", "Fixture baseline")
                output = subprocess.check_output(
                    cli + ["begin", "--init", "--helm-log", str(log), "--upd-id", "UPD1", *flags],
                    cwd=temp, env=env,
                )
                self.assertLess(len(output), 16 * 1024, "leave headroom for request and hook output")
                result = json.loads(output)
                documents = {doc["path"]: doc for doc in result["instructions"]}
                expected = [entry["source"].removeprefix("../")
                            for entry in config["profiles"][channel]["artifacts"]]
                self.assertEqual(list(documents), expected)
                self.assertIn(f"contract/runtime-{channel}.md", documents)
                self.assertNotIn(f"contract/runtime-{'cli' if channel == 'ide' else 'ide'}.md", documents)
                self.assertNotIn("contract/ide-chat-titles.md", documents)
                for doc in documents.values():
                    self.assertEqual(sha256(doc["content"].encode()).hexdigest(), doc["sha256"])
                done = json.loads(subprocess.check_output(
                    cli + ["finish", "--helm-log", str(log), "--upd-id", "UPD1", "--upd-line", "1",
                           "--started-from", result["start"]["hash"],
                           "--request-hash", result["request"]["request_hash"], "--result", "Checked.",
                           "--commit-title", "Check fixture"],
                    cwd=temp, env=env,
                ))
                self.assertGreater(done["result_line"], 1)
                self.assertEqual(len(done["commits"]), 1)
                self.assertIn(b"Checked.", git("show", f"HEAD:{log.name}"))
                self.assertEqual(git("status", "--porcelain"), b"")


if __name__ == "__main__":
    unittest.main()
