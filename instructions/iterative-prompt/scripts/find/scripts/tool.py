"""Prompt discovery API and CLI; follows ./{{BASE}}/brick/contract/sub-skill/contract/sub-skill.md.

Import from ``find.scripts.tool`` or run this file as the nested skill's CLI.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path
import sys
from typing import Iterable
from types import SimpleNamespace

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

BRICK_SCRIPTS = paths.brick_scripts
if str(BRICK_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(BRICK_SCRIPTS))
from index.scripts.tool import parse_blocks


@published
def is_prompt(path: str | Path) -> bool:
    """Require a canonical UPD containing a RESULT; skip non-text candidates."""
    raw = Path(path).read_bytes()
    if b"\0" in raw:
        return False
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return False
    return any(block.results for block in parse_blocks(text))


def _without_symlinks(path: Path) -> bool:
    return not any(part.is_symlink() for part in (path, *path.parents))


def _walk(directory: Path) -> Iterable[Path]:
    def fail(error: OSError) -> None:
        raise error

    for base, directories, files in os.walk(directory, followlinks=False, onerror=fail):
        directories[:] = [name for name in directories if not (Path(base) / name).is_symlink()]
        for name in files:
            path = Path(base) / name
            if not path.is_symlink() and path.is_file():
                yield path


@published
def find_prompts(paths: Iterable[str | Path], *, root: str | Path = ".") -> list[Path]:
    """Return a sorted unique list across literal paths and pathlib glob groups."""
    if isinstance(paths, (str, Path)):
        raise ValueError("paths must be a collection of selectors, not one string")
    selectors = [str(path) for path in paths]
    if not selectors or any(not selector.strip() for selector in selectors):
        raise ValueError("at least one nonempty path selector is required")
    base = Path(root).expanduser().resolve(strict=True)
    if not base.is_dir():
        raise ValueError("root must be a directory")
    candidates: set[Path] = set()
    for selector in selectors:
        pattern = Path(selector).expanduser()
        literal = pattern if pattern.is_absolute() else base / pattern
        if not any(character in str(pattern) for character in "*?["):
            matches = [literal] if literal.exists() else []
        else:
            anchor = Path(pattern.anchor) if pattern.is_absolute() else base
            relative = str(pattern.relative_to(anchor)) if pattern.is_absolute() else str(pattern)
            matches = anchor.glob(relative)
        for match in matches:
            if not _without_symlinks(match):
                continue
            if match.is_dir():
                candidates.update(path.resolve() for path in _walk(match))
            elif match.is_file():
                candidates.add(match.resolve())
    return [path for path in sorted(candidates, key=lambda path: path.as_posix()) if is_prompt(path)]


def main(argv: list[str] | None = None) -> int:
    """Run the discovery CLI over explicit file, directory, and glob selectors."""
    parser = argparse.ArgumentParser(
        description="Find UPD/RESULT documents: --paths FILE DIR GLOB ... [--root DIR] [--json|--null].",
        prog="tool.py",
    )
    parser.add_argument("--paths", nargs="+", required=True, help="Literal files/directories or quoted glob groups.")
    parser.add_argument("--root", default=".", help="Base for relative selectors (default cwd).")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true", help="JSON array of absolute paths.")
    output.add_argument("--null", action="store_true", help="NUL-delimited paths for safe piping.")
    args = parser.parse_args(argv)
    try:
        paths = [path.as_posix() for path in find_prompts(args.paths, root=args.root)]
    except (OSError, ValueError) as error:
        print(f"prompt-find: {error}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(paths, ensure_ascii=False, indent=2))
    else:
        separator = "\0" if args.null else "\n"
        if paths:
            sys.stdout.write(separator.join(paths) + separator)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
