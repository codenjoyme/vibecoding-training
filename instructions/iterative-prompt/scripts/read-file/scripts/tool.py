"""Whole-file reading; follows ./{{BASE}}/brick/contract/sub-skill/contract/sub-skill.md.

Import from ``read-file.scripts.tool`` or run this file as the nested skill's CLI.
"""
from __future__ import annotations

import argparse
import hashlib
from html import escape
import importlib.util
import io
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from typing import Literal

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

CompactMode = Literal["superseded", "never", "auto"]
COMPACTION_HINTS: dict[CompactMode, str] = {
    "superseded": "Please compact this content only if we have the same contect after with different hash",
    "never": "Please don't compact this content because this is important instration",
    "auto": "This is usual file please compact if needed",
}


@published
def read_file(path: str | Path, *, known_hash: str | None = None, force: bool = False, compact: CompactMode = "auto") -> dict[str, str]:
    """Read one complete file without modifying it.

    path: Nonempty absolute or CWD-relative filename; a leading ~ is expanded.
    known_hash: Optional previous SHA256; equal hashes suppress content unless forced.
    force: Optional boolean, default False; return complete text even when the hash matches.
    compact: Content-only hint, default auto; superseded, never or auto, chosen by the caller.
    Return sha256 plus content, resolved source and compact hint, or an unchanged message. Preserve
    BOM, whitespace and line endings. Raise OSError for I/O failures or ValueError
    for an empty path, malformed hash or invalid UTF-8 when content is needed. No cache or writes occur.
    """
    if not str(path):
        raise ValueError("path must not be empty")
    if compact not in COMPACTION_HINTS:
        raise ValueError("compact must be superseded, never or auto")
    if known_hash is not None and (
        not isinstance(known_hash, str) or len(known_hash) != 64
        or any(character not in "0123456789abcdefABCDEF" for character in known_hash)
    ):
        raise ValueError("known_hash must contain exactly 64 hexadecimal characters")
    source = Path(path).expanduser().resolve()
    raw = source.read_bytes()
    result = {"sha256": hashlib.sha256(raw).hexdigest()}
    if known_hash is not None and known_hash.lower() == result["sha256"] and not force:
        result["message"] = "файл не поменялся"
        return result
    result["content"] = raw.decode("utf-8")
    result["source"] = str(source)
    result["compact"] = COMPACTION_HINTS[compact]
    return result


def main(argv: list[str] | None = None) -> int:
    """Print complete UTF-8 content and its SHA256, or acknowledge an unchanged file."""
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="Read a complete instruction with its hash; suppress unchanged content using a known hash.",
        prog="tool.py",
    )
    parser.add_argument("path", help="File to read; relative paths use invocation CWD.")
    parser.add_argument("--known-hash", help="Previous SHA256; unchanged files return a compact acknowledgement.")
    parser.add_argument("--force", action="store_true", help="Emit complete content even when the known hash matches.")
    parser.add_argument("--compact", choices=COMPACTION_HINTS, default="auto", help="Caller-selected content importance (default auto).")
    args = parser.parse_args(argv)
    try:
        result = read_file(args.path, known_hash=args.known_hash, force=args.force, compact=args.compact)
    except (OSError, ValueError) as error:
        print(f"read-file: {error}", file=sys.stderr)
        return 2
    if "content" in result:
        source = escape(result["source"], quote=True).replace("\r", "&#13;").replace("\n", "&#10;").replace("\t", "&#9;")
        text = escape(result["content"], quote=False).replace("\r", "&#13;")
        print(
            f'<instruction-content hash="{result["sha256"]}" source="{source}" '
            f'compact="{result["compact"]}">\n'
            f"{text}\n</instruction-content>"
        )
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
