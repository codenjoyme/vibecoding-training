"""Docker transport adapter for the canonical cli-test-runner (no runner copy).

Usage: python iterative-prompt/tests/run_snapshots.py --suite index|find|read-file|write|status|watch|beep|main|all
       [--update] [--image df-iterative-prompt-test] [--pattern '*.md']
The image is built by the existing case1 PowerShell launcher. Archive transport
also works when Docker Desktop cannot bind-mount the host drive. Only versioned
skill source/test assets are copied; .env and private work/requests are excluded.
"""
from __future__ import annotations

import argparse
import difflib
import io
from pathlib import Path
import shlex
import subprocess
import tarfile
import uuid

ROOT = Path(__file__).resolve().parents[2]
SUITES = {
    "main": "iterative-prompt/tests/case1/scenarios",
    "index": "iterative-prompt/scripts/index/tests/case1/scenarios",
    "write": "iterative-prompt/scripts/write/tests/case1/scenarios",
    "find": "iterative-prompt/scripts/find/tests/case1/scenarios",
    "read-file": "iterative-prompt/scripts/read-file/tests/case1/scenarios",
    "status": "iterative-prompt/scripts/status/tests/case1/scenarios",
    "watch": "iterative-prompt/scripts/watch/tests/case1/scenarios",
    "beep": "iterative-prompt/scripts/beep/tests/case1/scenarios",
}


def archive_source() -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as archive:
        for root in ("iterative-prompt", "agent-harness/scripts", "hooks/scripts", "env-loader/scripts"):
            for path in sorted((ROOT / root).rglob("*")):
                if not path.is_file():
                    continue
                relative = path.relative_to(ROOT)
                if any(part in {"__pycache__", "work", "requests", ".git"} for part in relative.parts):
                    continue
                if path.name == ".env" or path.suffix == ".pyc":
                    continue
                archive.add(path, arcname=relative.as_posix(), recursive=False)
        archive.add(ROOT / "cli-test-runner/run-scenarios.sh", arcname="runner.sh")
    return buffer.getvalue()


def capture(container: str, path: str) -> bytes:
    output = subprocess.run(["docker", "cp", f"{container}:/workspace/{path}", "-"],
                            capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(output)) as archive:
        return archive.extractfile(archive.getmembers()[0]).read()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=(*SUITES, "all"), default="all")
    parser.add_argument("--update", action="store_true", help="Capture golden output; review diff before commit.")
    parser.add_argument("--image", default="df-iterative-prompt-test")
    parser.add_argument("--pattern", default="*.md")
    args = parser.parse_args()
    suites = list(SUITES) if args.suite == "all" else [args.suite]
    container = "ip-snapshot-" + uuid.uuid4().hex[:12]
    commands = [
        "bash /tmp/runner.sh --engine --scenarios-dir " + shlex.quote("/workspace/" + SUITES[suite])
        + " --pattern " + shlex.quote(args.pattern) for suite in suites
    ]
    engine = 'sed "s/\\r$//" /workspace/runner.sh > /tmp/runner.sh; ' + " && ".join(commands)
    subprocess.run(["docker", "create", "--name", container, "--entrypoint", "bash",
                    args.image, "-c", engine], check=True, capture_output=True)
    failures = 0
    try:
        subprocess.run(["docker", "cp", "-", f"{container}:/workspace"],
                       input=archive_source(), check=True, capture_output=True)
        subprocess.run(["docker", "start", "-a", container], check=True)
        exit_code = subprocess.run(["docker", "inspect", "--format", "{{.State.ExitCode}}", container],
                                   capture_output=True, text=True, check=True).stdout.strip()
        if exit_code != "0":
            raise RuntimeError(f"Snapshot engine exited {exit_code}")
        for suite in suites:
            directory = SUITES[suite]
            for path in sorted((ROOT / directory).glob(args.pattern)):
                relative = path.relative_to(ROOT).as_posix()
                actual = capture(container, relative).replace(b"\r\n", b"\n")
                expected = path.read_bytes().replace(b"\r\n", b"\n")
                if args.update:
                    path.write_bytes(actual)
                elif actual.rstrip(b"\n") != expected.rstrip(b"\n"):
                    failures += 1
                    print("".join(difflib.unified_diff(
                        expected.decode().splitlines(True), actual.decode().splitlines(True),
                        fromfile=relative, tofile="captured",
                    )))
    finally:
        subprocess.run(["docker", "rm", "-f", container], check=True, capture_output=True)
    print(f"Snapshots: {'captured; review required' if args.update else 'checked'}; differences={failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())