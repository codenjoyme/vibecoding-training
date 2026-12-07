"""Publish instruction content through destination-specific adapters.

Follows ./{{BASE}}/brick/contract/sub-skill/contract/sub-skill.md.
CLI: python ./{{BASE}}/creating-instructions/scripts/write-entrypoints/scripts/tool.py
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
from collections.abc import Sequence


_tool = Path(__file__).resolve()
_skill = _tool.parents[1]
_local_scripts = _skill.parent if _skill.parent.name == "scripts" else _tool.parent
_locator_error = None
try:
    _path = _local_scripts.parent.parent / "brick/scripts/locator/scripts/tool.py"
    _spec = importlib.util.spec_from_file_location("_brick_locator", _path)
    _locator = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_locator)
    paths, published = _locator.locate(_tool), _locator.published
except Exception as error:  # Optional infrastructure only, never business imports.
    _locator_error = error
    paths = SimpleNamespace(
        subskill_root=_skill, brick_scripts=_local_scripts,
        brick_root=_skill.parent.parent if _skill.parent.name == "scripts" else None,
        bricks_root=None, factory_root=None, workspace_root=None,
    )
    published = lambda function: function


CURSOR_PREFIX = (
    "---\n"
    "description: Main instruction orchestrator for the project\n"
    "globs:\n"
    "alwaysApply: true\n"
    "---\n\n"
)


def _destination(workspace: str | Path, relative: str) -> Path:
    root = Path(workspace).resolve(strict=True)
    if not root.is_dir():
        raise ValueError(f"workspace is not a directory: {root}")
    target = root / relative
    if not target.resolve().is_relative_to(root):
        raise ValueError(f"destination resolves outside workspace: {relative}")
    if target.is_dir():
        raise ValueError(f"destination is a directory: {relative}")
    return target


def _store(content: str, workspace: str | Path, relative: str, prefix: str = "") -> Path:
    data = (prefix + content).encode("utf-8")
    target = _destination(workspace, relative)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(data)
        os.replace(temporary, target)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return target


@published
def write_copilot(content: str, workspace: str | Path = ".") -> Path:
    """Replace the Copilot entrypoint with the supplied content."""
    return _store(content, workspace, ".github/copilot-instructions.md")


@published
def write_cursor(content: str, workspace: str | Path = ".") -> Path:
    """Replace the Cursor entrypoint, adding always-on rule frontmatter."""
    return _store(content, workspace, ".cursor/rules/core-instructions.mdc", CURSOR_PREFIX)


@published
def write_claude(content: str, workspace: str | Path = ".") -> Path:
    """Replace the project-local Claude entrypoint."""
    return _store(content, workspace, ".claude/CLAUDE.md")


@published
def write_claude_root(content: str, workspace: str | Path = ".") -> Path:
    """Replace the root Claude entrypoint."""
    return _store(content, workspace, "CLAUDE.md")


@published
def write_agent(content: str, workspace: str | Path = ".") -> Path:
    """Replace the singular root AGENT.md entrypoint."""
    return _store(content, workspace, "AGENT.md")


_DESTINATIONS = {
    "copilot": (".github/copilot-instructions.md", write_copilot),
    "cursor": (".cursor/rules/core-instructions.mdc", write_cursor),
    "claude": (".claude/CLAUDE.md", write_claude),
    "claude-root": ("CLAUDE.md", write_claude_root),
    "agent": ("AGENT.md", write_agent),
}


@published
def write_entrypoints(
    destinations: Sequence[str],
    *,
    content_file: str | Path | None = None,
    text: str | None = None,
    workspace: str | Path = ".",
) -> list[Path]:
    """Validate all selections, then replace the selected instruction files."""
    if (content_file is None) == (text is None):
        raise ValueError("provide exactly one of content_file or text")
    if isinstance(destinations, str) or not destinations:
        raise ValueError("destinations must be a nonempty sequence of names")
    names = list(destinations)
    if len(set(names)) != len(names):
        raise ValueError("duplicate destinations are not allowed")
    for name in names:
        if name not in _DESTINATIONS:
            raise ValueError(f"unknown destination: {name}")
        _destination(workspace, _DESTINATIONS[name][0])
    content = Path(content_file).read_bytes().decode("utf-8") if content_file is not None else text
    if content is None:
        raise ValueError("content is required")
    content.encode("utf-8")
    return [_DESTINATIONS[name][1](content, workspace) for name in names]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--content-file", type=Path, help="UTF-8 content file (caller-CWD-relative)")
    source.add_argument("--text", help="Literal instruction content")
    parser.add_argument("--workspace", type=Path, default=Path("."), help="Existing project directory")
    parser.add_argument("--destinations", nargs="+", required=True, choices=_DESTINATIONS)
    args = parser.parse_args(argv)
    try:
        written = write_entrypoints(
            args.destinations, content_file=args.content_file, text=args.text,
            workspace=args.workspace,
        )
    except (OSError, UnicodeError, ValueError) as error:
        parser.exit(2, f"write-entrypoints: {error}\n")
    root = args.workspace.resolve()
    print(json.dumps([path.relative_to(root).as_posix() for path in written], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
