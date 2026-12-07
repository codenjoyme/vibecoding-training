"""Batch iterative-prompt ingress and completion without owning model execution.

Contract: ./{{BASE}}/brick/contract/sub-skill/contract/sub-skill.md
"""
from __future__ import annotations

import argparse
from collections.abc import Mapping, Sequence
from difflib import SequenceMatcher
import importlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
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
    paths = SimpleNamespace(subskill_root=_skill, brick_scripts=_local_scripts)
    published = lambda function: function

if str(paths.brick_scripts) not in sys.path:
    sys.path.insert(0, str(paths.brick_scripts))
from index.scripts.tool import Block, Document, parse_blocks
from status.scripts import tool as status
from write.scripts import tool as writer

_COMPACTION_HINTS = importlib.import_module("read-file.scripts.tool").COMPACTION_HINTS
_BRICK = paths.brick_scripts.parent
_ASSEMBLER = paths.brick_scripts / "assemble/scripts/tool.py"
_ASSEMBLY_CONFIG = _BRICK / "assembly/config.yaml"
_UNCHANGED = "файл не поменялся"
_TRAILER = "Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"


def _sha256(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[a-fA-F0-9]{64}", value):
        raise ValueError("known hashes must contain exactly 64 hexadecimal characters")
    return value.lower()


def _prepare(
    init: bool, known_hashes: Mapping[str, str] | None, known_sha256: Sequence[str], cli: bool,
) -> list[dict[str, str]]:
    if not init and known_hashes is None and not known_sha256:
        return []
    retained = {name: _sha256(digest) for name, digest in (known_hashes or {}).items()}
    digests = {_sha256(digest) for digest in known_sha256}
    channel = "cli" if cli else "ide"
    result = subprocess.run(
        [sys.executable, str(_ASSEMBLER), "--config", str(_ASSEMBLY_CONFIG),
         "--profile", channel, "--format", "json"],
        capture_output=True, encoding="utf-8",
    )
    if result.returncode:
        raise ValueError(f"context assembly for {channel} failed: {result.stderr.strip()}")
    instructions = {}
    for artifact in json.loads(result.stdout)["artifacts"]:
        path = Path(artifact["resolved_path"])
        if not path.is_relative_to(_BRICK.parent) or path.suffix != ".md" or artifact["encoding"] != "utf-8":
            raise ValueError(f"{channel}: expected a UTF-8 Markdown instruction inside the Bricks root: {path}")
        name = Path(os.path.relpath(path, _BRICK)).as_posix()
        if name in instructions:
            raise ValueError(f"{channel}: duplicate instruction: {name}")
        digest = artifact["sha256"]
        instructions[name] = {
            "path": name, "sha256": digest, "source": str(path),
            "compact": _COMPACTION_HINTS[artifact["compact"]],
            "content": _UNCHANGED if digest in digests or digest == retained.get(name) else artifact["content"],
        }
    if not instructions:
        raise ValueError(f"{channel}: no instructions selected in {_ASSEMBLY_CONFIG}")
    unknown = retained.keys() - instructions.keys()
    if unknown:
        raise ValueError(f"unknown instruction in this profile: {', '.join(sorted(unknown))}")
    return list(instructions.values())


def _absolute(cwd: Path, path: str | Path) -> Path:
    return Path(os.path.abspath(cwd / Path(path).expanduser()))


def _number(upd_id: str) -> int:
    if not re.fullmatch(r"UPD[1-9][0-9]*", upd_id, re.IGNORECASE | re.ASCII):
        raise ValueError("expected --upd-id in UPDn format with a positive number")
    return int(upd_id[3:])


@published
def begin_prompt(
    helm_log: str | Path, *, cwd: str | Path = ".", init: bool = False,
    known_hashes: Mapping[str, str] | None = None, known_sha256: Sequence[str] = (), message: str | None = None,
    upd_id: str | None = None, upd_line: int | None = None, cli: bool = False,
) -> dict[str, object]:
    """Prepare instruction context, register one UPD and return its processed-input candidate."""
    if (message is None) == (upd_id is None):
        raise ValueError("begin requires exactly one chat message or existing UPD id")
    if upd_line is not None and upd_line < 1:
        raise ValueError("UPD line must be positive")
    launch = Path(cwd).expanduser().resolve(strict=True)
    log = _absolute(launch, helm_log)
    instructions = _prepare(init, known_hashes, known_sha256, cli)
    ingress = None
    if message is not None:
        ingress = writer.route_prompt(str(log), message, line=upd_line, cli=cli)
        number, line = ingress["upd"], ingress["upd_line"]
    else:
        number = _number(upd_id)
        line = Document.read(log).select(number, upd_line).start + 1
    start = status.start_prompt_status(
        str(log), f"UPD{number}", cwd=str(launch), upd_line=line, ingress=ingress,
    )
    document = Document.read(log)
    block = document.select(number, start["upd-line"])
    process = (ingress is None or ingress["process"]) and block.state != "placeholder" and bool(block.body)
    request_end = block.results[0].start - block.start if block.results else None
    request_text = "".join(block.text.splitlines(keepends=True)[:request_end])
    return {
        "instructions": instructions, "ingress": ingress, "start": start, "process": process,
        "request": {"text": request_text, "revision": document.revision,
                    "request_hash": block.request_hash, "upd_line": block.start + 1,
                    "previous_results": [result.text for result in block.results]},
        "hooks_output": status.last_hooks_output(),
    }


def _journal_entries(path: Path) -> list[tuple[int, dict]]:
    if not path.exists():
        return []
    entries = []
    with path.open(encoding="utf-8-sig") as file:
        for line, text in enumerate(file, 1):
            if not text.strip():
                continue
            try:
                row = json.loads(text)
            except json.JSONDecodeError as error:
                raise ValueError(f"invalid status journal record at {path}:{line}") from error
            if not isinstance(row, dict):
                raise ValueError(f"invalid status journal record at {path}:{line}")
            entries.append((line, row))
    return entries


def _start_line(journal: Path, log: Path, upd_id: str, line: int, started_from: str) -> int:
    entries = _journal_entries(journal)
    matches = [
        (n, row) for n, row in entries
        if row.get("status") == "start" and row.get("hash") == started_from
    ]
    if len(matches) != 1:
        raise ValueError("expected exactly one matching start in the configured status journal")
    start_line, row = matches[0]
    if (row.get("upd-id") != upd_id or row.get("upd-line") != line or
            not isinstance(row.get("helm-log"), str) or Path(row["helm-log"]).resolve() != log):
        raise ValueError("finish target does not match its start record; use legacy status for relocation")
    if any(n > start_line and record.get("status") == "finish" and record.get("started_from") == started_from
           for n, record in entries):
        raise ValueError("start is already finished; inspect its RESULT and commit instead of retrying finish")
    return start_line


def _git(
    root: Path, *args: str, allowed: tuple[int, ...] = (0,), data: bytes | None = None,
) -> subprocess.CompletedProcess[bytes]:
    pathspec = [] if args[0] == "check-ignore" else ["--literal-pathspecs"]
    result = subprocess.run(
        ["git", "--no-pager", *pathspec, "-C", str(root), *args],
        input=data, capture_output=True, timeout=60, check=False,
    )
    if result.returncode not in allowed:
        detail = (result.stderr or result.stdout).decode("utf-8", errors="replace").strip()
        raise ValueError(f"git {args[0]} failed in {root} (exit {result.returncode}): {detail}")
    return result


def _index_log(path: Path) -> tuple[Path, str, bytes | None]:
    repositories = status.discover_repositories(path.parent)
    if not repositories:
        raise ValueError(f"helm-log is outside a Git working tree: {path}")
    root = repositories[0]
    relative = path.relative_to(root).as_posix()
    entries = _git(root, "ls-files", "--stage", "-z", "--", relative).stdout.split(b"\0")[:-1]
    if not entries:
        return root, relative, None
    mode, oid, stage = entries[0].split(b"\t", 1)[0].split()
    if len(entries) != 1 or stage != b"0" or mode not in (b"100644", b"100755"):
        raise ValueError(f"expected a regular, merged index entry for helm-log: {path}")
    return root, relative, _git(root, "cat-file", "blob", oid.decode("ascii")).stdout


def _line_changes(old: list[str], new: list[str], old_offset: int = 0, new_offset: int = 0) -> list[dict]:
    if old == new:
        return []
    matcher = SequenceMatcher(None, [s.rstrip("\r\n") for s in old], [s.rstrip("\r\n") for s in new])
    changes = []

    def add(kind: str, a: int, b: int, c: int, d: int) -> None:
        changes.append({"kind": kind, "index": [old_offset + a + 1, old_offset + b],
                        "worktree": [new_offset + c + 1, new_offset + d]})

    for tag, a, b, c, d in matcher.get_opcodes():
        if tag != "equal":
            add("text", a, b, c, d)
            continue
        start = None
        for i in range(b - a + 1):
            if a + i < b and old[a + i] != new[c + i]:
                if start is None:
                    start = i
            elif start is not None:
                add("eol", a + start, a + i, c + start, c + i)
                start = None
    return changes


def _log_scope(document: Document, baseline: bytes | None, target: Block | None) -> tuple[list[dict], bytes]:
    """Compare before/after the canonical occurrence; put the indexed target back for Git conversion checks."""
    bom = b"\xef\xbb\xbf"
    old = (baseline or b"").decode("utf-8-sig")
    old_lines = old.splitlines(keepends=True)
    new_lines = document.text.splitlines(keepends=True)
    if target is None:
        changes = _line_changes(old_lines, new_lines)
        candidate = document.text
    elif baseline is None and len(document.blocks) == 1:
        return [], b""
    else:
        previous = [block for block in parse_blocks(old) if block.number == target.number]
        current = [block for block in document.blocks if block.number == target.number]
        start, end = target.start, target.end + 1
        before, after = new_lines[:start], new_lines[end:]
        if previous:
            if len(previous) != len(current):
                raise ValueError(f"cannot match the indexed occurrence of UPD{target.number} unambiguously")
            indexed = previous[current.index(target)]
            a, b = indexed.start, indexed.end + 1
        else:
            a = b = max(0, len(old_lines) - len(after))
            if not after:
                # The writer may finish the prior line and add a separator when appending a new UPD.
                prefix = "".join(before)
                first = prefix.find("\n")
                newline = "\r\n" if first > 0 and prefix[first - 1] == "\r" else "\n"
                old_prefix = old if "\r\n" in old else old.replace("\n", newline)
                gap = "" if old_prefix.endswith(newline * 2) else (
                    newline if old_prefix.endswith(newline) else newline * 2
                )
                if prefix != old and prefix != old_prefix and gap and prefix.endswith(gap):
                    before = prefix[:-len(gap)].splitlines(keepends=True)
        changes = _line_changes(old_lines[:a], before)
        changes.extend(_line_changes(old_lines[b:], after, b, end))
        candidate = "".join(before + old_lines[a:b] + after)
    old_bom = (baseline or b"").startswith(bom)
    new_bom = document.raw.startswith(bom)
    if old_bom != new_bom:
        changes.insert(0, {"kind": "text", "index": [1, 1], "worktree": [1, 1]})
    return changes, (bom if new_bom else b"") + candidate.encode("utf-8")


def _guard_log_scope(document: Document, target: Block) -> None:
    root, relative, baseline = _index_log(document.path)
    changes, candidate = _log_scope(document, baseline, target)
    if not changes:
        return
    # Allow already-configured checkout conversion only if Git proves the outside bytes stage identically.
    if (baseline is not None and all(row["kind"] == "eol" for row in changes)
            and candidate.replace(b"\r\n", b"\n") == baseline):
        normalized = document.raw.replace(b"\r\n", b"\n")
        expected = _git(root, "hash-object", "--no-filters", "--stdin", data=normalized).stdout
        projected = _git(root, "hash-object", f"--path={relative}", "--stdin", data=document.raw).stdout
        if expected == projected:
            return

    def span(lines: list[int]) -> str:
        first, last = lines
        return f"after {last}" if first > last else str(first) if first == last else f"{first}-{last}"

    detail = "; ".join(
        f"{'EOL-only' if row['kind'] == 'eol' else 'text'} "
        f"(index {span(row['index'])}; worktree {span(row['worktree'])})" for row in changes
    )
    raise ValueError(f"{document.path}: changes outside UPD{target.number}: {detail}; "
                     "use legacy completion with partial staging or resolve those changes separately")


def _diagnose_logs(helm_logs: Sequence[Path], cwd: Path, upd_id: str | None, upd_line: int | None) -> list[dict]:
    if (upd_id is not None and len(helm_logs) != 1) or (upd_id is None and upd_line is not None):
        raise ValueError("UPD selectors require one --helm-log and --upd-id")
    reports = []
    for path in helm_logs:
        document = Document.read(_absolute(cwd, path))
        _, _, baseline = _index_log(document.path)
        target = document.select(_number(upd_id), upd_line) if upd_id is not None else None
        changes, _ = _log_scope(document, baseline, target)
        reports.append({"path": str(document.path), "tracked": baseline is not None, "changes": changes})
    return reports


def _require_empty_index(root: Path) -> None:
    if _git(root, "diff", "--cached", "--quiet", allowed=(0, 1)).returncode:
        raise ValueError(f"repository already has staged changes: {root}")


def _commit_scope(
    log: Path, journal: Path | None, launch: Path, extra: Sequence[str | Path],
) -> tuple[dict[Path, list[str]], list[str]]:
    scope: dict[Path, list[str]] = {}
    omitted: list[str] = []
    candidates = [(log, False, False)]
    if journal is not None:
        candidates.append((journal, True, False))
    candidates.extend((_absolute(launch, path), False, True) for path in extra)
    for path, optional, explicit in candidates:
        if path.is_symlink() and (path == log or path == journal):
            raise ValueError(f"refusing a symlink lifecycle path: {path}")
        owner_path = path.parent.resolve()
        repositories = status.discover_repositories(owner_path)
        if not repositories:
            if optional:
                omitted.append(str(path))
                continue
            raise ValueError(f"commit path is outside a Git working tree: {path}")
        root = repositories[0]
        relative = (owner_path / path.name).relative_to(root).as_posix()
        entry = _git(root, "ls-files", "--stage", "-z", "--", relative).stdout
        if path.is_dir() and not (explicit and entry.startswith(b"160000 ") and entry.count(b"\0") == 1):
            raise ValueError(f"commit path must be a file or a tracked Gitlink: {path}")
        if explicit and not entry and not (path.is_file() or path.is_symlink()):
            raise ValueError(f"commit path is neither a file nor a tracked deletion: {path}")
        if not entry and _git(root, "check-ignore", "-q", "--", f"./{relative}", allowed=(0, 1)).returncode == 0:
            if optional:
                omitted.append(str(path))
                continue
            raise ValueError(f"commit path is ignored: {path}")
        files = scope.setdefault(root, [])
        if relative not in files:
            files.append(relative)
    for root in scope:
        _require_empty_index(root)
    return scope, omitted


def _commit(scope: dict[Path, list[str]], prefix: str, title: str) -> list[dict[str, str]]:
    commits: list[dict[str, str]] = []
    for root in sorted(scope, key=lambda path: (-len(path.parts), str(path))):
        files = scope[root]
        try:
            _git(root, "add", "--", *files)
            if not _git(root, "diff", "--cached", "--quiet", "--", *files, allowed=(0, 1)).returncode:
                continue
            branches = [f"Includes {row['commit']} from {Path(row['root']).name}."
                        for row in commits if Path(row["root"]).is_relative_to(root)]
            message = "\n\n".join([f"{prefix} {title}", *branches, _TRAILER])
            # Explicit paths keep a Git hook or another caller's staged files out of the commit.
            _git(root, "commit", "-m", message, "--", *files)
            oid = _git(root, "rev-parse", "HEAD").stdout.decode("ascii").strip()
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            raise ValueError(
                f"RESULT and status were recorded; Git completion failed: {error}; "
                f"completed commits: {json.dumps(commits, ensure_ascii=False)}"
            ) from error
        commits.append({"root": str(root), "commit": oid})
    return commits


@published
def finish_prompt(
    helm_log: str | Path, upd_id: str, upd_line: int, started_from: str, request_hash: str, result: str,
    *, cwd: str | Path = ".", commit_title: str | None = None,
    commit_paths: Sequence[str | Path] = (), result_index: int | None = None,
) -> dict[str, object]:
    """Append one RESULT, finish status and optionally make scoped local commits."""
    if not re.fullmatch(r"[a-f0-9]{8}", started_from):
        raise ValueError("expected an 8-character lowercase start hash")
    if not re.fullmatch(r"[a-f0-9]{64}", request_hash):
        raise ValueError("expected a full lowercase request SHA256")
    launch = Path(cwd).expanduser().resolve(strict=True)
    path = _absolute(launch, helm_log)
    editor = writer.Editor.read(path)
    number = _number(upd_id)
    upd_id = f"UPD{number}"
    block = editor.document.select(number, upd_line)
    if block.request_hash != request_hash:
        raise ValueError("request changed; reload it through index and process amendments before finishing")
    writer.validate_fragment(result)
    next_result = len(block.results) + 1
    if result_index is not None and result_index != next_result:
        raise ValueError(f"expected --result-index {next_result}")
    if result_index is None and next_result != 1 and block.state != "placeholder":
        raise ValueError(f"existing RESULT; pass --result-index {next_result} for a new section")

    log = editor.document.path
    settings = status.resolve_settings(launch)
    autocommit = settings["ITERATIVE_PROMPT_AUTOCOMMIT"]
    journal = status.resolve_status_dir(launch) / "status.jsonl" if settings["ITERATIVE_PROMPT_TRACE"] else None
    start_line = None if journal is None else _start_line(journal, log, upd_id, upd_line, started_from)
    scope: dict[Path, list[str]] = {}
    omitted: list[str] = []
    if autocommit:
        if not commit_title or not commit_title.strip() or len(commit_title.splitlines()) != 1 or "\n" in commit_title or "\r" in commit_title:
            raise ValueError("autocommit requires a nonempty single-line --commit-title")
        scope, omitted = _commit_scope(log, journal, launch, commit_paths)
        _guard_log_scope(editor.document, block)

    tags = "".join(f" ~{tag}~" for tag in block.tags)
    heading = f"### RESULT ({upd_id}{tags})"
    editor.insert(editor.offset(block.end + 1), heading + editor.newline * 2 + result,
                  revision=editor.document.revision)
    result_line = editor.document.select(number, upd_line).results[-1].start + 1
    try:
        finish = status.finish_prompt_status(
            started_from, cwd=str(launch), helm_log=str(log), upd_id=upd_id,
            upd_line=upd_line, request_hash=request_hash,
        )
    except (OSError, ValueError) as error:
        raise ValueError(f"RESULT was appended; guarded status finish failed: {error}") from error
    hooks = status.last_hooks_output()
    if finish["result-lines"]:
        result_line = finish["result-lines"][-1]
    if finish["autocommit"] != autocommit:
        raise ValueError("RESULT and status were recorded; autocommit changed, so no commit was attempted")
    name = finish["helm-name"] or status.helm_name(log)
    section = f"_{result_index}" if result_index is not None else ""
    if scope:
        try:
            for root in scope:
                _require_empty_index(root)
            current = Document.read(log)
            _guard_log_scope(current, current.select(number, upd_line))
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            raise ValueError(f"RESULT and status were recorded; no commit was attempted: {error}") from error
    commits = _commit(scope, f"[{name}_{upd_id}{section}]", commit_title.strip()) if scope else []
    tracking = None
    if journal is not None:
        finish_line = next(
            (n for n, row in reversed(_journal_entries(journal))
             if n > start_line and row.get("status") == "finish"
             and row.get("started_from") == started_from and row.get("hash") == finish["hash"]),
            None,
        )
        tracking = {"path": str(journal), "start_line": start_line, "finish_line": finish_line}
    return {"finish": finish, "result_line": result_line, "section": result_index, "tracking": tracking,
            "commits": commits, "omitted": omitted, "hooks_output": hooks}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    phases = parser.add_subparsers(dest="phase", required=True)
    begin = phases.add_parser("begin", help="Prepare context and start one UPD.")
    finish = phases.add_parser("finish", help="Append a guarded RESULT and close one UPD section.")
    diagnose = phases.add_parser("diagnose", help="Compare explicit helm-logs with the Git index without writing.")
    for phase in (begin, finish):
        phase.add_argument("--cwd", type=Path, default=Path("."))
        phase.add_argument("--helm-log", type=Path, required=True)
        phase.add_argument("--upd-line", type=int, required=phase is finish)
    diagnose.add_argument("--cwd", type=Path, default=Path("."))
    diagnose.add_argument("--helm-log", type=Path, action="append", required=True)
    diagnose.add_argument("--upd-id")
    diagnose.add_argument("--upd-line", type=int)
    begin.add_argument("--init", action="store_true")
    begin.add_argument("--known-hash", action="append", default=[], metavar="[PATH=]SHA256")
    begin.add_argument("--cli", action="store_true")
    target = begin.add_mutually_exclusive_group(required=True)
    target.add_argument("--message")
    target.add_argument("--message-file", type=Path)
    target.add_argument("--upd-id")
    for option in ("--upd-id", "--started-from", "--request-hash"):
        finish.add_argument(option, required=True)
    outcome = finish.add_mutually_exclusive_group(required=True)
    outcome.add_argument("--result")
    outcome.add_argument("--result-file", type=Path)
    finish.add_argument("--result-index", type=int)
    finish.add_argument("--commit-title")
    finish.add_argument("--commit-path", action="append", type=Path, default=[])
    args = parser.parse_args(argv)
    try:
        if args.phase == "begin":
            hashes = {}
            digests = []
            for entry in args.known_hash:
                name, separator, digest = entry.rpartition("=")
                if not separator:
                    digests.append(entry)
                elif not name or name in hashes:
                    raise ValueError("each path in --known-hash PATH=SHA256 must be nonempty and unique")
                else:
                    hashes[name] = digest
            message = (_absolute(args.cwd, args.message_file).read_bytes().decode("utf-8")
                       if args.message_file else args.message)
            output = begin_prompt(
                args.helm_log, cwd=args.cwd, init=args.init, known_hashes=hashes or None,
                known_sha256=digests, message=message,
                upd_id=args.upd_id, upd_line=args.upd_line, cli=args.cli,
            )
        elif args.phase == "finish":
            result = (_absolute(args.cwd, args.result_file).read_bytes().decode("utf-8")
                      if args.result_file else args.result)
            output = finish_prompt(
                args.helm_log, args.upd_id, args.upd_line, args.started_from, args.request_hash, result,
                cwd=args.cwd, commit_title=args.commit_title, commit_paths=args.commit_path,
                result_index=args.result_index,
            )
        else:
            output = _diagnose_logs(args.helm_log, args.cwd, args.upd_id, args.upd_line)
        sys.stdout.buffer.write((json.dumps(output, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        return 0
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(2, f"prompt-lifecycle: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
